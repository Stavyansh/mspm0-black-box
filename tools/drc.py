import json
import sys
import subprocess
import collections

for d in sys.argv[1:]:
    subprocess.run(
        [
            "kicad-cli",
            "pcb",
            "drc",
            "--refill-zones",
            "--save-board",
            "--schematic-parity",
            "--severity-all",
            "--format",
            "json",
            "-o",
            d + "/drc.json",
            d + "/MSPM0.kicad_pcb",
        ],
        capture_output=True,
    )
    j = json.load(open(d + "/drc.json"))
    v = j["violations"]
    print(
        "==", d, "violations", len(v), "unconnected", len(j["unconnected_items"]), "parity", len(j["schematic_parity"])
    )
    print(collections.Counter((x["severity"], x["type"]) for x in v + j["schematic_parity"]))
    for x in ([q for q in v if q["severity"] == "error"] + j["unconnected_items"] + j["schematic_parity"])[:14]:
        print(
            "  ",
            x["severity"],
            x["type"],
            x["description"][:110],
            [
                (i["description"][:60], round(i["pos"]["x"] - 110, 1), round(i["pos"]["y"] - 70, 1))
                for i in x["items"][:2]
            ],
        )
