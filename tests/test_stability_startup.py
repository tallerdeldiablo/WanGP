"""CPU-only regression checks for the startup stream guard."""
import ast
import io
from pathlib import Path
from types import SimpleNamespace
import unittest

class StartupStreamTests(unittest.TestCase):
    def test_stream_guard(self):
        source = Path(__file__).resolve().parents[1] / "wgp.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        loop = next(node for node in tree.body if isinstance(node, ast.For)
                    and isinstance(node.target, ast.Name) and node.target.id == "_stream")
        code = compile(ast.Module(body=[loop], type_ignores=[]), str(source), "exec")

        class ClosedStream:
            def reconfigure(self, **kwargs):
                raise ValueError("closed")

        class ConfigurableStream:
            def reconfigure(self, **kwargs):
                self.options = kwargs

        stream = ConfigurableStream()
        for other in (None, io.StringIO(), ClosedStream()):
            exec(code, {"sys": SimpleNamespace(stdout=stream, stderr=other)})
        self.assertEqual(stream.options, {"encoding": "utf-8", "errors": "replace"})

if __name__ == "__main__":
    unittest.main()
