import io
import tempfile
from pathlib import Path

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase

from reference.legal import REQUIRED_KEYS, legal_copy
from reference.models import SocDegreeMap, SocOccupation, SocSkillMap

FAKE_CSVS = {
    "occupations.csv": "code,title\n9991,Test occupation one\n9992,Test occupation two\n",
    "degree_map.csv": "degree_subject,soc_code,reason\nTest Studies,9991,Fake reason for tests\n",
    "skill_map.csv": "skill,soc_code,reason\nTest skill,9992,Fake reason for tests\n",
}


class LoadSocTests(TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def load(self, **overrides):
        for name, text in {**FAKE_CSVS, **overrides}.items():
            (Path(self.dir.name) / name).write_text(text, encoding="utf-8")
        call_command("load_soc", dir=Path(self.dir.name), stdout=io.StringIO())

    def test_loads_fake_rows(self):
        self.load()
        self.assertEqual(SocOccupation.objects.count(), 2)
        self.assertEqual(SocDegreeMap.objects.get().soc_id, "9991")
        self.assertEqual(SocSkillMap.objects.get().reason, "Fake reason for tests")

    def test_reload_replaces_everything(self):
        self.load()
        self.load(**{
            "occupations.csv": "code,title\n9991,Renamed\n",
            "skill_map.csv": "skill,soc_code,reason\n",
        })
        self.assertEqual(list(SocOccupation.objects.values_list("title", flat=True)), ["Renamed"])
        self.assertEqual(SocSkillMap.objects.count(), 0)

    def test_unknown_code_is_rejected_and_tables_untouched(self):
        self.load()
        with self.assertRaisesMessage(CommandError, "unknown SOC code '0000'"):
            self.load(**{"degree_map.csv": "degree_subject,soc_code,reason\nX,0000,Y\n"})
        self.assertEqual(SocOccupation.objects.count(), 2)

    def test_bad_header_and_empty_reason_are_rejected(self):
        with self.assertRaisesMessage(CommandError, "header must be"):
            self.load(**{"occupations.csv": "soc,title\n"})
        with self.assertRaisesMessage(CommandError, "line 2: empty reason"):
            self.load(**{"skill_map.csv": "skill,soc_code,reason\nTest skill,9992,\n"})

    def test_shipped_csvs_load(self):
        call_command("load_soc", stdout=io.StringIO())
        # Every SOC 2020 unit group from GOV.UK, plus the re-coded editorial maps (see data/soc/README.md)
        self.assertEqual(SocOccupation.objects.count(), 412)
        self.assertEqual(SocDegreeMap.objects.count(), 66)
        self.assertEqual(SocSkillMap.objects.count(), 218)
        # Titles as GOV.UK's Skilled Worker eligible-occupations table gives them
        self.assertEqual(SocOccupation.objects.get(code="2133").title, "IT business analysts, architects and systems designers")
        self.assertEqual(SocOccupation.objects.get(code="2134").title, "Programmers and software development professionals")
        self.assertTrue(SocDegreeMap.objects.filter(degree_subject="Computer Science", soc_id="2134").exists())
        self.assertTrue(SocSkillMap.objects.filter(skill="Python", soc_id="2134").exists())


class LegalCopyTests(SimpleTestCase):
    def test_required_keys_are_present(self):
        copy = legal_copy()
        for key in REQUIRED_KEYS:
            self.assertTrue(copy[key].strip(), key)
