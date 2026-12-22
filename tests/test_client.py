"""Unit tests for CNDClient."""

import json
from unittest.mock import MagicMock, patch
import pytest
import requests

from cnd_client import (
    CNDClient,
    CNDAuthenticationError,
    CNDNotFoundError,
    CNDAPIError,
)
from cnd_client.models import Dashboard, FollowUpTool, Student


def _create_mock_response(status_code: int = 200, json_data: dict = None, content: bytes = b"", headers: dict = None):
    mock = MagicMock(spec=requests.Response)
    mock.status_code = status_code
    mock.headers = headers or {"Content-Type": "application/json"}
    if json_data is not None:
        mock.json.return_value = json_data
        mock.text = json.dumps(json_data)
    else:
        mock.json.side_effect = ValueError("No JSON")
        mock.text = content.decode("utf-8", errors="ignore") if content else ""
    mock.content = content
    return mock


def test_client_init_defaults():
    client = CNDClient()
    assert client.base_url == "https://inscriptions-lr-1.cnd.info/api/v6"
    assert client.token is None


def test_client_context_manager():
    with CNDClient() as client:
        assert client is not None


@patch.object(requests.Session, "post")
def test_login_success(mock_post):
    mock_post.return_value = _create_mock_response(
        status_code=200,
        json_data={"objectType": "login", "statusCode": 200, "access_token": "mocked_jwt_token"},
    )

    client = CNDClient(username="test_user", password="secret_password")
    res = client.login()

    assert res["statusCode"] == 200
    assert client.token == "mocked_jwt_token"
    mock_post.assert_called_once()


@patch.object(requests.Session, "post")
def test_login_failure_401(mock_post):
    mock_post.return_value = _create_mock_response(
        status_code=401,
        json_data={"objectType": "login", "statusCode": 401, "error": {"type": "Authorization Failed", "description": None}},
    )

    client = CNDClient(username="wrong_user", password="bad_password")
    with pytest.raises(CNDAuthenticationError) as exc_info:
        client.login()

    assert "Authorization Failed" in str(exc_info.value) or "Authentication failed" in str(exc_info.value)


@patch.object(requests.Session, "request")
def test_get_dashboard(mock_request):
    mock_request.return_value = _create_mock_response(
        status_code=200,
        json_data={
            "dashboard": {
                "nb_candidates": 200,
                "nb_teachers": 25,
                "nb_schools": 12,
            }
        },
    )

    client = CNDClient(token="valid_token")
    dashboard = client.get_dashboard()

    assert isinstance(dashboard, Dashboard)
    assert dashboard.nb_candidates == 200
    assert dashboard.nb_teachers == 25
    assert dashboard.nb_schools == 12


@patch.object(requests.Session, "request")
def test_get_followup_tool_version(mock_request):
    mock_request.return_value = _create_mock_response(
        status_code=200,
        json_data={
            "tool": {
                "version": "2023.2",
                "name": "followUp",
                "minorVersion": 2,
                "majorVersion": 2023,
            }
        },
    )

    client = CNDClient()
    tool = client.get_followup_tool_version()

    assert isinstance(tool, FollowUpTool)
    assert tool.version == "2023.2"
    assert tool.major_version == 2023


@patch.object(requests.Session, "request")
def test_get_students(mock_request):
    mock_request.return_value = _create_mock_response(
        status_code=200,
        json_data={
            "students": [
                {"id": 1, "firstName": "Alice", "lastName": "Dupont"},
                {"id": 2, "firstName": "Bob", "lastName": "Martin"},
            ]
        },
    )

    client = CNDClient(token="valid_token")
    students = client.get_students()

    assert len(students) == 2
    assert isinstance(students[0], Student)
    assert students[0].first_name == "Alice"
    assert students[1].first_name == "Bob"


@patch.object(requests.Session, "request")
def test_404_not_found(mock_request):
    mock_request.return_value = _create_mock_response(
        status_code=404,
        json_data={"statusMessage": "Student not found"},
    )

    client = CNDClient(token="valid_token")
    with pytest.raises(CNDNotFoundError):
        client.get_student(999)


@patch.object(requests.Session, "get")
def test_download_file(mock_get, tmp_path):
    fake_content = b"PDF_FILE_BINARY_CONTENT"
    mock_get.return_value = _create_mock_response(
        status_code=200,
        content=fake_content,
        headers={"Content-Type": "application/pdf"},
    )

    client = CNDClient(token="valid_token")
    out_file = tmp_path / "cert.pdf"
    content = client.download_file("123", destination_path=str(out_file))

    assert content == fake_content
    assert out_file.read_bytes() == fake_content
