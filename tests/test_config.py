from pathlib import Path

from sidetector.config import load_journals, select_journals


def test_load_journals_reads_seed_config() -> None:
    journals = load_journals(Path("config/journals.yml"))
    assert len(journals) == 4
    assert journals[0].journal_title == "Educational Technology Research and Development"
    assert journals[1].manual_check_urls
    assert journals[2].alternate_official_channels


def test_select_journals_defaults_to_active_only() -> None:
    journals = load_journals(Path("config/journals.yml"))
    selected = select_journals(journals)
    assert [item.journal_title for item in selected] == [
        "Educational Technology Research and Development",
        "Technology, Pedagogy and Education",
    ]
