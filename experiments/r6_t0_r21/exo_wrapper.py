"""Apply the one-expression NPZ filename fix in an isolated ExoPlaSim process."""
import inspect
from textwrap import dedent

def install(module):
    source = dedent(inspect.getsource(module.Model.integritycheck))
    old = 'self.postprocess(ncfile[:-3],"example.nl",crashifbroken=False)'
    new = 'self.postprocess(ncfile.removesuffix(self.extension),"example.nl",crashifbroken=False)'
    if source.count(old) != 1:
        raise ValueError("Pinned ExoPlaSim wrapper body changed")
    namespace = vars(module).copy()
    exec(compile(source.replace(old, new), "<ExoPlaSim 3.4.2 integritycheck suffix fix>", "exec"), namespace)
    module.Model.integritycheck = namespace["integritycheck"]
