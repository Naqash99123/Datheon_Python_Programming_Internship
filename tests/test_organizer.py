import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from task_3_organizer.organizer import organize


class OrganizerTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.log = io.StringIO()

    def sort(self, apply=True, recursive=False):
        with redirect_stdout(self.log):
            return organize(self.root, apply, recursive)

    def test_preview(self):
        (self.root / "file.pdf").touch()
        self.assertEqual(self.sort(False), (1, 0, 0))
        self.assertEqual(list(self.root.iterdir()), [self.root / "file.pdf"])
        self.assertIn("Documents", self.log.getvalue())

    def test_categories_and_second_run(self):
        cases = {"a.PDF": "Documents", "b.png": "Images", "c.MOV": "Videos",
                 "d.zip": "Archives", "e.py": "Code", "untitled": "Other"}
        for name in cases:
            (self.root / name).write_text(name)
        self.assertEqual(self.sort(), (6, 0, 0))
        for name, folder in cases.items():
            self.assertEqual((self.root / folder / name).read_text(), name)
        self.assertEqual(self.sort(recursive=True), (0, 0, 0))

    def test_duplicate_names(self):
        for i in range(3):
            (self.root / "a.jpg").write_text(str(i))
            self.sort()
        for i, name in enumerate(["a.jpg", "a (1).jpg", "a (2).jpg"]):
            self.assertEqual((self.root / "Images" / name).read_text(), str(i))

    def test_nested_and_skipped(self):
        sub = self.root / "test folder"
        sub.mkdir()
        for name in ["a.txt", ".private", "b.part"]:
            (sub / name).touch()
        self.assertEqual(self.sort()[0], 0)
        self.assertEqual(self.sort(recursive=True), (1, 2, 0))
        self.assertTrue((sub / "Documents/a.txt").exists())

    def test_permission_failure(self):
        (self.root / "a.pdf").write_text("keep")
        with patch("task_3_organizer.organizer.shutil.move", side_effect=PermissionError("Denied")):
            self.assertEqual(self.sort(), (0, 0, 1))
        self.assertEqual((self.root / "a.pdf").read_text(), "keep")
        self.assertFalse((self.root / "Documents/a.pdf").exists())
        self.assertIn("Denied", self.log.getvalue())

    def test_blocked_category_continues(self):
        for name in ["Documents", "a.pdf", "b.jpg"]:
            (self.root / name).touch()
        self.assertEqual(self.sort()[2], 1)
        self.assertTrue((self.root / "Documents").is_file())
        self.assertTrue((self.root / "a.pdf").exists())
        self.assertTrue((self.root / "Images/b.jpg").exists())

    def test_linked_destination(self):
        (self.root / "Images").symlink_to(self.root, target_is_directory=True)
        (self.root / "a.png").touch()
        self.assertEqual(self.sort(), (0, 1, 1))
        self.assertTrue((self.root / "a.png").exists())

    def test_mac_packages_stay_intact(self):
        for name in ["Demo.app", "Video.download", "Album.photoslibrary"]:
            folder = self.root / name
            folder.mkdir()
            (folder / "data.txt").write_text("original")
        self.assertEqual(self.sort(recursive=True), (0, 3, 0))
        for folder in self.root.iterdir():
            self.assertEqual((folder / "data.txt").read_text(), "original")

    def test_direct_package_selection(self):
        self.root = self.root / "Demo.app" / "Contents"
        self.root.mkdir(parents=True)
        (self.root / "program").touch()
        self.assertEqual(self.sort(), (0, 0, 1))
        self.assertTrue((self.root / "program").exists())
