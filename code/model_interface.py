"""Provider-independent teaching boundary. FixtureModel never calls a real model."""
from dataclasses import dataclass
from typing import Protocol, Literal

@dataclass(frozen=True)
class GenerationConfig:
    max_output_tokens:int=256
    temperature:float=0.

@dataclass(frozen=True)
class ModelResult:
    text:str
    finish_reason:Literal['stop','length','error']
    model_revision:str
    input_tokens:int|None=None
    output_tokens:int|None=None

class TextModel(Protocol):
    def generate(self,prompt:str,config:GenerationConfig)->ModelResult: ...

class FixtureModel:
    """Replay authored responses to test control flow, not language capability."""
    def __init__(self,responses):
        self.responses=list(responses);self.calls=[]
    def generate(self,prompt,config):
        self.calls.append({'prompt':prompt,'config':config})
        if not self.responses:raise RuntimeError('Fixture responses exhausted')
        return self.responses.pop(0)
