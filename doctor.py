"""Read-only environment diagnostics for WanGP. Run: python doctor.py"""
import importlib.metadata as metadata
import platform
import shutil
import subprocess
import sys
from pathlib import Path

def main():
    print("OS:", platform.platform())
    print("Python:", sys.version.split()[0])
    print("Free disk GiB:", round(shutil.disk_usage(Path(__file__).resolve().parent).free / 2**30, 1))
    for package in ("torch", "torchvision", "torchaudio", "transformers", "diffusers", "gradio", "numpy", "triton", "triton-windows"):
        try:
            print(f"{package}: {metadata.version(package)}")
        except metadata.PackageNotFoundError:
            print(f"{package}: not installed")
    try:
        import psutil
        print("RAM GiB:", round(psutil.virtual_memory().total / 2**30, 1))
    except ImportError:
        print("RAM: unavailable (psutil not installed)")
    try:
        import torch
        print("CUDA build:", torch.version.cuda)
        print("ROCm build:", getattr(torch.version, "hip", None))
        if torch.cuda.is_available():
            for index in range(torch.cuda.device_count()):
                props = torch.cuda.get_device_properties(index)
                print(f"GPU {index}: {props.name}, VRAM {props.total_memory / 2**30:.1f} GiB")
        else:
            mps = getattr(torch.backends, "mps", None)
            print("CUDA/ROCm unavailable; MPS:", bool(mps and mps.is_available()))
        if torch.__version__.split("+")[0] in ("2.8.0", "2.9.0"):
            print("WARNING: WanGP documentation reports memory/performance issues with this PyTorch version.")
    except Exception as exc:
        print("PyTorch diagnostic failed:", type(exc).__name__, str(exc))
    print("\nDependency consistency:")
    return subprocess.call([sys.executable, "-m", "pip", "check"])

if __name__ == "__main__":
    raise SystemExit(main())
