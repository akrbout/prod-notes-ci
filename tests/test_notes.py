def test_search_returns_matching_note(client, auth_headers, existing_note):
    # Arrange
    query = existing_note["title"]

    # Act
    response = client.get(
        "/notes",
        params={"search": query},
        headers=auth_headers,
    )

    # Assert
    assert response.status_code == 200
    notes = response.json()
    assert any(
        note["id"] == existing_note["id"]
        for note in notes
    )


def test_search_returns_empty_list(client, auth_headers, existing_note):
    # Arrange
    query = "Несуществующая заметка"

    # Act
    response = client.get(
        "/notes",
        params={"search": query},
        headers=auth_headers,
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == []
