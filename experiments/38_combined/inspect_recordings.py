import json
from pathlib import Path

root = Path("../04_multi_echo/data")

for name in ("tx","rx","wsrt0"):
    meta = root/f"{name}.sigmf-meta"
    data = root/f"{name}.sigmf-data"

    metadata = json.loads(meta.read_text())

    print("\n==============================")
    print("RECORDING:",name.upper())
    print("==============================")

    info = metadata.get("global",{})

    print("Sample rate:",info.get("core:sample_rate"))
    print("Data type:",info.get("core:datatype"))
    print("Description:",info.get("core:description"))
    print("Size MB:",round(data.stat().st_size/1024**2,2))

    for capture in metadata.get("captures",[]):
        print("Frequency:",capture.get("core:frequency"))
        print("Timestamp:",capture.get("core:datetime"))
        print("Sample start:",capture.get("core:sample_start"))

    rate = info.get("core:sample_rate")

    if rate and info.get("core:datatype")=="ci16_le":
        samples = data.stat().st_size//4
        print("Complex samples:",samples)
        print("Duration:",samples/rate,"seconds")

    print("\nFull metadata:")
    print(json.dumps(metadata,indent=2))
