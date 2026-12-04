"""In-memory Northbridge teaching service. No network, persistence, or real booking."""
from dataclasses import dataclass
from datetime import datetime,timedelta,timezone
from threading import RLock
import copy,hashlib,json
TZ=timezone(timedelta(hours=7))

class ToolError(Exception):
    def __init__(self,code,message):super().__init__(message);self.code=code

@dataclass(frozen=True)
class UserContext:
    user_id:str
    role:str='student'
    active:bool=True

ROOMS=({'id':'Alder','capacity':6,'accessible':True,'fixed_projector':False},
       {'id':'Birch','capacity':4,'accessible':False,'fixed_projector':None},
       {'id':'Cedar','capacity':8,'accessible':True,'fixed_projector':True})
SCHEMAS={
 'search_rooms':{'start':str,'end':str,'min_capacity':int,'accessible_only':bool},
 'reserve_room':{'room_id':str,'start':str,'end':str,'group_size':int,'accessible_required':bool,'idempotency_key':str},
 'get_reservation':{'reservation_id':str},
 'get_operation':{'idempotency_key':str},
 'cancel_reservation':{'reservation_id':str,'idempotency_key':str}}

def parse_time(value):
    try:dt=datetime.fromisoformat(value)
    except (ValueError,TypeError):raise ToolError('invalid_time','Use an offset-aware ISO timestamp')
    if dt.tzinfo is None or dt.utcoffset() is None:raise ToolError('invalid_time','Timezone offset required')
    try:return dt.astimezone(TZ)
    except (OverflowError,ValueError):raise ToolError('invalid_time','Timestamp is outside the supported local date range')

def validate_proposal(name,args):
    if type(name) is not str or name not in SCHEMAS:raise ToolError('unknown_tool','Tool is not in the allowlist')
    if not isinstance(args,dict) or set(args)!=set(SCHEMAS[name]):
        raise ToolError('invalid_schema','Supply exactly the declared argument fields')
    clean={}
    for key,typ in SCHEMAS[name].items():
        value=args[key]
        if type(value) is not typ:raise ToolError('invalid_type',f'Wrong type for {key}')
        if typ is str and (not value or len(value)>200):raise ToolError('invalid_value','Invalid string length')
        if key in ['group_size','min_capacity'] and value<1:raise ToolError('invalid_value','Positive group size required')
        clean[key]=value
    if 'start' in clean:
        start,end=parse_time(clean['start']),parse_time(clean['end'])
        if end<=start:raise ToolError('invalid_interval','End must follow start')
        if start.date()!=end.date():raise ToolError('invalid_interval','Teaching service uses same-day intervals')
        clean['start']=start.isoformat();clean['end']=end.isoformat()
    return clean

def payload_hash(name,args):
    return hashlib.sha256(json.dumps({'tool':name,'arguments':args},sort_keys=True).encode()).hexdigest()

def parse_proposal(text):
    def unique(pairs):
        result={}
        for key,value in pairs:
            if key in result:raise ToolError('invalid_schema','Duplicate JSON key')
            result[key]=value
        return result
    try:proposal=json.loads(text,object_pairs_hook=unique)
    except (ValueError,TypeError,RecursionError):raise ToolError('invalid_json','Malformed proposal')
    if type(proposal) is not dict or set(proposal)!={'tool','arguments'} or type(proposal['tool']) is not str:
        raise ToolError('invalid_schema','Expected tool and arguments')
    return proposal['tool'],validate_proposal(proposal['tool'],proposal['arguments'])

class ReservationService:
    def __init__(self,now='2026-12-03T09:00:00+07:00'):
        self.now=parse_time(now)
        if self.now.date().isoformat()<'2026-08-01':raise ValueError('This simulator uses the current policy regime')
        self.rooms={r['id']:dict(r) for r in ROOMS};self.reservations={};self.operations={}
        self.approvals={};self.version=0;self.lock=RLock()
    def _user(self,ctx):
        if (not isinstance(ctx,UserContext) or type(ctx.user_id) is not str or not ctx.user_id
                or type(ctx.role) is not str or ctx.role not in ['student','staff'] or type(ctx.active) is not bool):
            raise ToolError('unauthenticated','Trusted user context required')
        if not ctx.active:raise ToolError('inactive_user','Active identity required')
    def _interval_policy(self,ctx,args):
        start,end=parse_time(args['start']),parse_time(args['end'])
        if start<=self.now:raise ToolError('past_start','Start must be in the future')
        horizon=7 if ctx.role=='student' else 30
        if (start.date()-self.now.date()).days>horizon:raise ToolError('horizon','Advance window exceeded')
        if end-start>timedelta(hours=2 if ctx.role=='student' else 3):raise ToolError('duration','Duration limit exceeded')
        return start,end
    def _free(self,room_id,start,end):
        return not any(r['room_id']==room_id and r['status']=='active'
            and start<parse_time(r['end']) and parse_time(r['start'])<end for r in self.reservations.values())
    def approve(self,ctx,name,args,ttl_minutes=15):
        """Trusted UI/harness hook, deliberately NOT a registered model tool."""
        self._user(ctx);args=validate_proposal(name,args)
        if name not in ['reserve_room','cancel_reservation']:raise ToolError('invalid_approval','Write action required')
        if type(ttl_minutes) is not int or ttl_minutes<=0:raise ValueError('Positive approval lifetime required')
        with self.lock:
            token=f'approval-{len(self.approvals)+1:04d}'
            self.approvals[token]={'user':ctx.user_id,'hash':payload_hash(name,args),
                                  'expires':self.now+timedelta(minutes=ttl_minutes),'consumed':False}
            return token
    def _approval(self,ctx,name,args,token):
        grant=self.approvals.get(token) if type(token) is str else None
        if grant is None or grant['user']!=ctx.user_id or grant['hash']!=payload_hash(name,args):
            raise ToolError('approval_required','Approval must match this user and exact operation')
        if grant['consumed'] or self.now>=grant['expires']:raise ToolError('approval_expired','Approval unavailable')
        return grant
    def _owned(self,ctx,reservation_id):
        r=self.reservations.get(reservation_id)
        if r is None or r['owner']!=ctx.user_id:raise ToolError('not_found','No visible reservation with that ID')
        return r
    def dispatch(self,ctx,name,args,approval=None):
        """One local atomic operation. Identity and approval are out-of-band."""
        self._user(ctx);args=validate_proposal(name,args)
        with self.lock:
            if name=='search_rooms':
                start,end=self._interval_policy(ctx,args)
                rooms=[dict(r) for r in self.rooms.values() if r['capacity']>=args['min_capacity']
                       and (not args['accessible_only'] or r['accessible']) and self._free(r['id'],start,end)]
                return {'status':'ok','rooms':sorted(rooms,key=lambda r:(r['capacity'],r['id'])),
                        'observed_at':self.now.isoformat(),'state_version':self.version}
            if name=='get_reservation':return {'status':'ok','reservation':copy.deepcopy(self._owned(ctx,args['reservation_id'])),'state_version':self.version}
            if name=='get_operation':
                op=self.operations.get((ctx.user_id,args['idempotency_key']))
                return {'status':'ok','found':op is not None,'receipt':copy.deepcopy(op['receipt']) if op else None}
            key=(ctx.user_id,args['idempotency_key']);digest=payload_hash(name,args)
            if key in self.operations:
                old=self.operations[key]
                if old['hash']!=digest:raise ToolError('idempotency_conflict','Key already names a different operation')
                return {'status':'ok','receipt':copy.deepcopy(old['receipt']),'replayed':True}
            grant=self._approval(ctx,name,args,approval)
            if name=='reserve_room':
                start,end=self._interval_policy(ctx,args);room=self.rooms.get(args['room_id'])
                if room is None:raise ToolError('unknown_room','Unknown room')
                if args['group_size']>room['capacity']:raise ToolError('capacity','Room is too small')
                if args['accessible_required'] and not room['accessible']:raise ToolError('accessibility','Accessible room required')
                future=sum(r['owner']==ctx.user_id and r['status']=='active' and parse_time(r['start'])>self.now for r in self.reservations.values())
                if ctx.role=='student' and future>=2:raise ToolError('reservation_limit','Two future student reservations already exist')
                if not self._free(room['id'],start,end):raise ToolError('conflict','Room no longer available')
                rid=f'R{len(self.reservations)+1:04d}';self.version+=1
                self.reservations[rid]={'id':rid,'owner':ctx.user_id,'organizer':ctx.user_id,'room_id':room['id'],
                    'start':args['start'],'end':args['end'],'group_size':args['group_size'],
                    'accessible_required':args['accessible_required'],'status':'active','created_version':self.version}
                receipt={'action':'reserve_room','reservation_id':rid,'state_version':self.version,'outcome':'reserved'}
            else:
                r=self._owned(ctx,args['reservation_id'])
                if r['status']=='active':
                    if parse_time(r['start'])-self.now<timedelta(hours=1):raise ToolError('cancellation_window','Teaching service requires one hour notice')
                    r['status']='cancelled';self.version+=1
                receipt={'action':'cancel_reservation','reservation_id':r['id'],'state_version':self.version,'outcome':'cancelled'}
            self.operations[key]={'hash':digest,'receipt':copy.deepcopy(receipt)};grant['consumed']=True
            return {'status':'ok','receipt':receipt,'replayed':False}
    def snapshot(self):
        with self.lock:return {'version':self.version,'reservations':copy.deepcopy(self.reservations),
                               'operation_count':len(self.operations)}
