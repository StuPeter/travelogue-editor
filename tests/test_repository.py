"""Repository packaging and install behavior; no GitHub or user-profile mutations."""
import sys
import tempfile
import unittest
import json
import hashlib
import zipfile
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"scripts"))
from repository import META,SKILLS,assemble,inventory,validate_links
from install_local import install
from build_release import build


sys.path.insert(0, str(SKILLS / "photo-story-magazine" / "scripts"))
from proof_board import render


class RepositoryTests(unittest.TestCase):
    def test_board(self):
        root = SKILLS / "photo-story-magazine" / "assets" / "specimens"
        image = "landscape.png"
        pair = dict(left=image, right=image, beat="<test>", intensity=4, density=1)
        plan = dict(name="沿途", title="山", covers=[image]*3, spreads=[pair]*3)
        result = render(plan, root)
        self.assertEqual(result.count("<article"), 3)
        self.assertEqual(result.count("检查连续重复"), 1)
        self.assertIn("&lt;test&gt;", result)
        self.assertNotIn("<test>", result)
        pair["density"] = 0
        with self.assertRaises(ValueError):
            render(plan, root)
        pair["density"] = 3
        plan["covers"] = ["missing.png"]
        with self.assertRaises(FileNotFoundError):
            render(plan, root)


    def test_release_contains_full_and_platform_packages(self):
        with tempfile.TemporaryDirectory() as temp:
            result=build(Path(temp)/"release")
            self.assertEqual(len(result),3)
            lite=next(item for item in result if "platform-lite" in item["file"])
            path=Path(temp)/"release"/lite["file"]
            self.assertLess(path.stat().st_size,10_000_000)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),lite["sha256"])
            with zipfile.ZipFile(path) as archive:
                self.assertIn("SKILL.md",archive.namelist())
                self.assertIsNone(archive.testzip())
            sums=(path.parent/"SHA256SUMS.txt").read_text(encoding="ascii")
            self.assertIn(lite["sha256"],sums)

    def test_main_is_self_contained_and_source_is_single_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            result=assemble("photo-story-magazine",Path(temp)/"main")
            validate_links(result)
            self.assertTrue((result/"skills/photo-magazine-cover/cover-guide.md").is_file())
            self.assertNotIn("../photo-magazine-cover/SKILL.md",(result/"SKILL.md").read_text(encoding="utf-8"))
            self.assertFalse((SKILLS/"photo-story-magazine/skills").exists())
            self.assertTrue((result/"LICENSE").is_file())

    def test_install_preserves_previous_version_and_custom_files(self):
        with tempfile.TemporaryDirectory() as temp:
            target=Path(temp)/"profile/skills"
            old=target/"photo-story-magazine"; old.mkdir(parents=True)
            (old/"SKILL.md").write_text("previous local version",encoding="utf-8")
            (old/"local-note.txt").write_text("keep my note",encoding="utf-8")
            result,backup=install(target)
            self.assertEqual((backup/"photo-story-magazine/SKILL.md").read_text(encoding="utf-8"),"previous local version")
            self.assertEqual((result/"photo-story-magazine/local-note.txt").read_text(encoding="utf-8"),"keep my note")
            self.assertIn("旅图编辑",(result/"photo-story-magazine/SKILL.md").read_text(encoding="utf-8"))
            validate_links(result/"photo-story-magazine")
            self.assertTrue((result/"photo-magazine-cover/SKILL.md").is_file())


if __name__=="__main__":
    unittest.main(verbosity=2)
