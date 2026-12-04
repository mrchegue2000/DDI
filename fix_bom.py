from pathlib import Path
p = Path(__file__).with_name("app_simple.py")
data = p.read_bytes()
if data.startswith(b"\xef\xbb\xbf"):
    p.write_bytes(data[3:])
    print("BOM removed")
else:
    print("No BOM found")
