"""Round 42 TRC1. Route the reviewed binding and empirical tables to their pinned implementations."""
from pathlib import Path
from . import week11_trc1_clock2 as binding,week11_trc_tables as table
def route(u):return binding if 'bind' in u else table
def design(u):
    m=route(u);q=m.design(u);q['inputs'].append(Path(m.__file__));return q
def fixture():return dict(binding=binding.fixture(),table=table.fixture())
def run(u,d,mode):return route(u).run(u,d,mode)
def check(u,d):return route(u).check(u,d)
