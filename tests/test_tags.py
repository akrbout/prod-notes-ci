def test_filter_by_tag_returns_only_matching(client, auth_headers, existing_note):
    # Arrange
    other = {"title": "Отчёт", "content": "Квартальный", "tag": "work"}
    client.post("/notes", json=other, headers=auth_headers)

    # Act
    response = client.get(
        "/notes",
        params={"tag": "work"},
        headers=auth_headers,
    )

    # Assert
    assert response.status_code == 200
    notes = response.json()
    assert [note["id"] for note in notes] == [existing_note["id"]]
