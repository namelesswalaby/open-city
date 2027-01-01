"""Check the files GitHub ships, including ignored paths if someone force-added them."""
import hashlib
from pathlib import Path
import subprocess
import sys

STATIONS = {"mods/base/radio/claude_radio", "mods/example/radio/open_frequency"}
AUDIO = {".mp3", ".ogg", ".wav", ".flac", ".m4a", ".aac", ".opus", ".wma", ".aiff"}
# Also catch an exact copy under a different name or outside a station.
REMOVED = {
    "082425a31f7191fc06a32464edeb0d6c68413e25df1a759561ef4a6b0793a13e",
    "09ea978d9db81daefdccec3e252681bb627f922b767deace0a25d06df9e309ff",
    "0efafbad9d9ea2854d42dcee249e20dde693b0bb7325552942a405491ba1dc6d",
    "0f46e2d0c6fe5626efca4736e261c08a5a13bb0a0215a15f32516a791a4b1bf7",
    "16120dea270eb191a1e96db30709a40b74a68a24ca0a2553587e3d401d166590",
    "18606a33861ca9b2d01d75c03b48bcbc26049629c34c0377402442f1a61411c5",
    "1dbcfdb182132fb228472d0d76c608a94bf8bdcb654b0c3a483a34b111374d20",
    "25bc53b49d4a1c3667ce252c305af802ba7493b75beef8f225f25a5fe3e9215f",
    "2da940da9ea14649447c12f6fff8405df38ed8cc4320014286ba586bca7e1dec",
    "332b28890dfc52cc8286a9ba3959670460a418c3bfb37b69a259e9cc383e4d12",
    "3c4c6b9c58757f5a48894636a9cbaa8e39654bea6350687cbdb2ce5afcc05759",
    "43557df0d959704e0cea1d05b71472806072b37dd8fadee32626158f414f748d",
    "4392f333500a3de167196bb6eb5eb269841e4e122a79f51072574143ac4bfa56",
    "45059b34b694fefb9a0c59f6a9f20205d8e81aa369884d61306a3dd8cd38f34f",
    "4dbf324b25353d21b9d2b9cd59bb68b6369a8673e8f11ea363fb4b22a4288699",
    "50edea201c251ad485e7aef0f85bdf00b5a51ec4abea1b2681da667ec7d6910a",
    "55a6a3f68bfa21655f551937573b8f94cb67ddb10a5e55df73905300884fddc7",
    "5b9a7ad4b91c6bb6a58607872bdc92d14364670291501548b067d1a7d026afe4",
    "5bc712515e25edb8dc6dd63d00189917fdd7d93ee0c2e0f8276b6fe20c5b7c4a",
    "5f42547b810410c00a191fd57812f010eedba2113de4fc503d8a13ec0e11fe6e",
    "6031c10523a5eca533b62347c3d22f663963e4f41043d55570670f16bee9af5b",
    "63a3fd07984265743ca4b107681a380c823c8f67495d3e57bebfe0b5f29f6f05",
    "744259b5fc37a3da6cf50756c5eccbfcf1b7a6a62a3af3f71a11dfd845b8b36b",
    "7915015f8d6195dab1d135ceeb9b113920c40c3d53069fa153b893cd02a6fda3",
    "7c9029295e96954b7966267a8e274a54adce3583e2c804c0b64b7146e3cb93ab",
    "7d0f5a6d5667856225ea9d594e58e5a1c67683890e9e2355bdb787b0c85ec154",
    "827e46ea986d107688ef43372d785a051cb0e369d6ab97f3fedf4e9a65bab0f6",
    "86e8ecf880cf55f91a177b8cfd9757909fe549a0c94db55a4220ab89b1f7e5f5",
    "8c3dd7a3df2090b80d5472e5cb209839d957bdf26d0489b3ac5a7414b18fd079",
    "8d1d2f6eca12c46966f640143c566d12129a10db2a684332dc694b59bd513c84",
    "8ffbf553d3b13164191b54fb95fe41b81c8fe291bfc49baef7450532996db8d7",
    "91d4eed964523966c10bd324691f9b8100ca5042938fce3d8b6c80995a219b15",
    "9798806c09db30e33aba3cbb7a0cec2bc58d8db5288a25e17ca4ccb240aa89da",
    "9a4ae9c280aeb0db567f07a918bea575b2e9f424f270a1ea6cca7745fcfb18cb",
    "9aac9afc1afa38faf19e2f008203af0cd3d2b1cace396aae9a7b5983ea08b5fd",
    "9b1d4a693fe3e79891fbaaeaa94ddcc49f028a366ce33c322b34bcbb782c3e2a",
    "a0c5e2457e1540cb4fffde352f970b6c77c889a14f15144a1cb5e00cc3be2ae9",
    "a2b5acff11cd41ffb72688b0becfa3660436616ef85798da5395b7adeb1cc515",
    "acfd1811b03ac538edab7a8fe4bac509b851c546613b30cbe707a10344cb5d41",
    "bb9cbf42669c466dfc6d2551899b96c70b17e3194dd1e60097ce99794a1550f4",
    "be8906cc6f22bd018ae49ff7057f677182c9244d2beedcf3c158cc7b212f1cd4",
    "c2c96466431edb05e7d5e5f1e2a29269d4e766f0926f13d556293878588b1caa",
    "d663071b282ec0e9f6e76017696038218e9d58251afae0a6135bd8be80d195b5",
    "d869651d82190180acb34308ace6b16c8f79d3cd51df26ea4e363b360b94f852",
    "da4a1262b1ac24e0cad0df26f001511eb0cc37ff54889531a34380a3011710c6",
    "ddb05c4adefb7d3374b1499ea472456bf935cd717aba7da96d889a45dbb064c0",
    "e4aa93aa3306a15552310d479dbc73360c0642721fabfb0e9504a186c565fbb8",
    "e5d312be975aa0b507d0115a8f2c5e6b6c8ab71512280d95e698c50c2e23c17d",
    "f0cfeb44d8897b42db9836181c6c5f90393e547a11f66164a5a7a971b292ab65",
    "f340942aa40145bd6ce825eb445e2c8bcec31e10e5de96c321a2a4bb97043d20",
    "f41406f418b81c04940ddcff919cd8dd22e45001f7cc6cba513b2df427b2a123",
    "f4859a8c947a33d698f8fe06e7186cf5d8d6bb9df57dc30ae9b011c38a30b15b",
    "f550a4ace8bf47609a4b5af0bc816d0afc3d50f498549558fc1ce0980abb28e2",
    "f68fdf909125b7f7b01f4fda5e34cf550b07bd70c60960e64954bb6eb96e0e19",
    "f73575da3c60a772ea9565c88bf4ceab923dc8a0b192169970155f43254004ef",
    "f99e28d35c3fd7badc1bd0d79889cc3c51e7d87b840eb53f08fa5d6afae390b9",
}


def check(paths):
    problems = []
    for path in paths:
        parts = path.as_posix().lower().split("/")
        if parts[:2] == ["mods", "namelesswalaby"]:
            problems.append(f"{path} belongs to the separate music mod")
            continue
        if "radio" in parts and parts[0] == "mods" and (path.suffix.lower() in AUDIO or path.name == "station.json"):
            station = "/".join(parts[:parts.index("radio") + 2])
            if station not in STATIONS:
                problems.append(f"{path} is outside the allowed stations")
                continue
        if path.suffix.lower() in AUDIO:
            with path.open("rb") as audio:
                if hashlib.sha256(audio.read()).hexdigest() in REMOVED:
                    problems.append(f"{path} matches a removed recording")
    return problems


if __name__ == "__main__":
    paths = subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"]).decode().split("\0")
    errors = check(Path(path) for path in paths if path and Path(path).is_file())
    for error in errors:
        print("PUBLIC RADIO FAIL", error)
    print("PUBLIC RADIO: FAIL" if errors else "PUBLIC RADIO: PASS")
    sys.exit(bool(errors))
