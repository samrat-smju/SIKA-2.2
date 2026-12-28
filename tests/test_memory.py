from sika.memory import MemoryStore


def test_memory_survives_store_restart(tmp_path):
    path = tmp_path / "memory.sqlite3"
    first = MemoryStore(path)
    memory_id = first.save("Project", "SIKA 2.2 is a Windows assistant.")

    second = MemoryStore(path)
    found = second.search("Windows assistant")

    assert len(found) == 1
    assert found[0].id == memory_id
    assert found[0].title == "Project"


def test_memory_upserts_title_without_duplicate(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    first_id = store.save("Preference", "Dark theme")
    second_id = store.save("preference", "Dark and light themes")

    assert first_id == second_id
    assert len(store.list_recent()) == 1
    assert store.list_recent()[0].content == "Dark and light themes"


def test_memory_delete_is_scoped_to_one_record(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    keep_id = store.save("Keep", "Keep this")
    remove_id = store.save("Remove", "Remove this")

    assert store.delete(remove_id) is True
    assert store.delete(remove_id) is False
    assert [item.id for item in store.list_recent()] == [keep_id]


def test_memory_search_treats_wildcards_as_literal_text(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    store.save("Percent", "Progress is 100% complete")

    assert len(store.search("%")) == 1
    assert store.search("_not_found_") == []
