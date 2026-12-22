"""Main client for interacting with the CND REST API."""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import requests
from requests.auth import HTTPBasicAuth

from .config import CNDConfig, DEFAULT_BASE_URL, DEFAULT_TIMEOUT
from .exceptions import (
    CNDAPIError,
    CNDAuthenticationError,
    CNDConnectionError,
    CNDNotFoundError,
    CNDValidationError,
)
from .models import (
    Contact,
    Dashboard,
    Entry,
    FileItem,
    FollowUpTool,
    Param,
    School,
    Student,
    Teacher,
)


class CNDClient:
    """HTTP Client for the CND REST API (v6.0)."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None,
        token: Optional[str] = None,
        timeout: Optional[float] = None,
        verify_ssl: Optional[bool] = None,
        config: Optional[CNDConfig] = None,
    ):
        """Initialize CNDClient with configuration or individual arguments."""
        if config is None:
            config = CNDConfig()

        self.base_url = (base_url or config.base_url).rstrip("/")
        self.username = username or config.username
        self.password = password or config.password
        self.token = token or config.token
        self.timeout = timeout if timeout is not None else config.timeout
        self.verify_ssl = verify_ssl if verify_ssl is not None else config.verify_ssl

        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "CND-Python-Client/1.0",
        })

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def close(self):
        """Close the underlying HTTP session."""
        self.session.close()

    # -------------------------------------------------------------------------
    # Authentication Methods
    # -------------------------------------------------------------------------

    def login(
        self,
        username: Optional[str] = None,
        password: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Authenticate using Basic Auth and retrieve JWT Bearer token.

        POST /login
        """
        user = username or self.username
        pwd = password or self.password

        if not user or not pwd:
            raise CNDAuthenticationError("Username and password must be provided for login.")

        url = f"{self.base_url}/login"
        try:
            response = self.session.post(
                url,
                auth=HTTPBasicAuth(user, pwd),
                timeout=self.timeout,
                verify=self.verify_ssl,
            )
        except requests.RequestException as exc:
            raise CNDConnectionError(f"Failed to connect to {url}: {exc}") from exc

        data = self._handle_response(response)

        # Extract token from response JSON or headers
        token = None
        if isinstance(data, dict):
            token = (
                data.get("access_token")
                or data.get("token")
                or data.get("jwt")
                or (data.get("data") if isinstance(data.get("data"), str) else None)
            )
            if not token and isinstance(data.get("data"), dict):
                token = data["data"].get("access_token") or data["data"].get("token")

        if not token:
            token = response.headers.get("access_token") or response.headers.get("Authorization")
            if token and token.startswith("Bearer "):
                token = token.split(" ", 1)[1]

        if token:
            self.token = token
            self.username = user
            self.password = pwd

        return data

    def refresh(self) -> Dict[str, Any]:
        """Refresh current JWT token before expiration.

        POST /refresh
        """
        data = self._request("POST", "/refresh")
        if isinstance(data, dict):
            token = (
                data.get("access_token")
                or data.get("token")
                or data.get("jwt")
            )
            if token:
                self.token = token
        return data

    # -------------------------------------------------------------------------
    # Dashboard & Tool
    # -------------------------------------------------------------------------

    def get_dashboard(self) -> Dashboard:
        """Retrieve contest main indicators and dashboard numbers.

        GET /dashboard
        """
        data = self._request("GET", "/dashboard")
        payload = data.get("dashboard", data) if isinstance(data, dict) else data
        return Dashboard.model_validate(payload)

    def get_followup_tool_version(self) -> FollowUpTool:
        """Retrieve last published version of follow-up tool.

        GET /followUpToolVersion
        """
        data = self._request("GET", "/followUpToolVersion")
        payload = data.get("tool", data) if isinstance(data, dict) else data
        return FollowUpTool.model_validate(payload)

    # -------------------------------------------------------------------------
    # Contacts & Parameters
    # -------------------------------------------------------------------------

    def get_contacts(self) -> List[Contact]:
        """Retrieve list of contacts.

        GET /contacts
        """
        data = self._request("GET", "/contacts")
        items = self._extract_list(data, "contacts")
        return [Contact.model_validate(item) for item in items]

    def get_params(self) -> List[Param]:
        """Retrieve list of contest parameters.

        GET /params
        """
        data = self._request("GET", "/params")
        items = self._extract_list(data, "params")
        return [Param.model_validate(item) for item in items]

    def get_param(self, param_type: str) -> Param:
        """Retrieve a specific contest parameter by its name/type.

        GET /params/0/{type}
        """
        data = self._request("GET", f"/params/0/{param_type}")
        payload = data.get("param", data) if isinstance(data, dict) else data
        return Param.model_validate(payload)

    # -------------------------------------------------------------------------
    # Schools
    # -------------------------------------------------------------------------

    def get_schools(self, opt: Optional[str] = None) -> List[School]:
        """Retrieve list of schools.

        GET /schools
        """
        params = {"opt": opt} if opt else None
        data = self._request("GET", "/schools", params=params)
        items = self._extract_list(data, "schools")
        return [School.model_validate(item) for item in items]

    def get_school(self, school_id: Union[int, str]) -> School:
        """Retrieve a specific school by ID.

        GET /schools/{id}
        """
        data = self._request("GET", f"/schools/{school_id}")
        payload = data.get("school", data) if isinstance(data, dict) else data
        return School.model_validate(payload)

    # -------------------------------------------------------------------------
    # Teachers
    # -------------------------------------------------------------------------

    def get_teachers(self, opt: Optional[str] = None) -> List[Teacher]:
        """Retrieve list of dance teachers.

        GET /teachers
        """
        params = {"opt": opt} if opt else None
        data = self._request("GET", "/teachers", params=params)
        items = self._extract_list(data, "teachers")
        return [Teacher.model_validate(item) for item in items]

    def get_teacher(self, teacher_id: Union[int, str]) -> Teacher:
        """Retrieve a dance teacher by ID.

        GET /teachers/{id}
        """
        data = self._request("GET", f"/teachers/{teacher_id}")
        payload = data.get("teacher", data) if isinstance(data, dict) else data
        return Teacher.model_validate(payload)

    def update_teacher(
        self,
        teacher_id: Union[int, str],
        field_type: str,
        value: Any,
    ) -> Dict[str, Any]:
        """Update a dance teacher field value.

        PUT /teachers/{id}/{type}/{value}
        """
        return self._request("PUT", f"/teachers/{teacher_id}/{field_type}/{value}")

    def delete_teacher(self, teacher_id: Union[int, str]) -> Dict[str, Any]:
        """Delete a dance teacher by ID.

        DELETE /teachers/{id}
        """
        return self._request("DELETE", f"/teachers/{teacher_id}")

    # -------------------------------------------------------------------------
    # Students
    # -------------------------------------------------------------------------

    def get_students(
        self,
        start_date: Optional[str] = None,
        opt: Optional[str] = None,
    ) -> List[Student]:
        """Retrieve list of students.

        GET /students
        """
        params: Dict[str, Any] = {}
        if start_date:
            params["startDate"] = start_date
        if opt:
            params["opt"] = opt
        data = self._request("GET", "/students", params=params or None)
        items = self._extract_list(data, "students")
        return [Student.model_validate(item) for item in items]

    def get_student(
        self,
        student_id: Union[int, str],
        opt: Optional[str] = None,
    ) -> Student:
        """Retrieve a student by ID.

        GET /students/{id}
        """
        params = {"opt": opt} if opt else None
        data = self._request("GET", f"/students/{student_id}", params=params)
        payload = data.get("student", data) if isinstance(data, dict) else data
        return Student.model_validate(payload)

    def update_student(
        self,
        student_id: Union[int, str],
        field_type: str,
        value: Any,
    ) -> Dict[str, Any]:
        """Update a student field value.

        PUT /students/{id}/{type}/{value}
        """
        return self._request("PUT", f"/students/{student_id}/{field_type}/{value}")

    def delete_student(self, student_id: Union[int, str]) -> Dict[str, Any]:
        """Delete a student by ID.

        DELETE /students/{id}
        """
        return self._request("DELETE", f"/students/{student_id}")

    # -------------------------------------------------------------------------
    # Entries (All, Duets, Individuals, Groups)
    # -------------------------------------------------------------------------

    def get_entries(
        self,
        teacher_id: Optional[Union[int, str]] = None,
        student_id: Optional[Union[int, str]] = None,
        opt: Optional[str] = None,
    ) -> List[Entry]:
        """Retrieve entries list.

        GET /entries
        """
        params: Dict[str, Any] = {}
        if teacher_id is not None:
            params["teacherid"] = teacher_id
        if student_id is not None:
            params["studentid"] = student_id
        if opt:
            params["opt"] = opt
        data = self._request("GET", "/entries", params=params or None)
        items = self._extract_list(data, "entries")
        return [Entry.model_validate(item) for item in items]

    def get_entry_by_nature(
        self,
        entry_id: Union[int, str],
        nature: str,
    ) -> Entry:
        """Retrieve an entry by ID and nature (e.g. 'duet', 'individual', 'group').

        GET /entries/{id}/{nature}
        """
        data = self._request("GET", f"/entries/{entry_id}/{nature}")
        payload = data.get("entry", data) if isinstance(data, dict) else data
        return Entry.model_validate(payload)

    def get_duets(
        self,
        teacher_id: Optional[Union[int, str]] = None,
        student_id: Optional[Union[int, str]] = None,
        opt: Optional[str] = None,
    ) -> List[Entry]:
        """Retrieve duet entries.

        GET /duets
        """
        params: Dict[str, Any] = {}
        if teacher_id is not None:
            params["teacherid"] = teacher_id
        if student_id is not None:
            params["studentid"] = student_id
        if opt:
            params["opt"] = opt
        data = self._request("GET", "/duets", params=params or None)
        items = self._extract_list(data, "duets", "entries")
        return [Entry.model_validate(item) for item in items]

    def get_duet(self, entry_id: Union[int, str]) -> Entry:
        """Retrieve a duet entry by ID.

        GET /duets/{id}
        """
        data = self._request("GET", f"/duets/{entry_id}")
        payload = data.get("duet", data.get("entry", data)) if isinstance(data, dict) else data
        return Entry.model_validate(payload)

    def update_duet(
        self,
        entry_id: Union[int, str],
        field_type: str,
        value: Any,
    ) -> Dict[str, Any]:
        """Update a duet entry.

        PUT /duets/{id}/{type}/{value}
        """
        return self._request("PUT", f"/duets/{entry_id}/{field_type}/{value}")

    def delete_duet(self, entry_id: Union[int, str]) -> Dict[str, Any]:
        """Delete a duet entry.

        DELETE /duets/{id}
        """
        return self._request("DELETE", f"/duets/{entry_id}")

    def get_individuals(
        self,
        teacher_id: Optional[Union[int, str]] = None,
        student_id: Optional[Union[int, str]] = None,
        opt: Optional[str] = None,
    ) -> List[Entry]:
        """Retrieve individual entries.

        GET /individuals
        """
        params: Dict[str, Any] = {}
        if teacher_id is not None:
            params["teacherid"] = teacher_id
        if student_id is not None:
            params["studentid"] = student_id
        if opt:
            params["opt"] = opt
        data = self._request("GET", "/individuals", params=params or None)
        items = self._extract_list(data, "individuals", "entries")
        return [Entry.model_validate(item) for item in items]

    def get_individual(self, entry_id: Union[int, str]) -> Entry:
        """Retrieve an individual entry by ID.

        GET /individuals/{id}
        """
        data = self._request("GET", f"/individuals/{entry_id}")
        payload = data.get("individual", data.get("entry", data)) if isinstance(data, dict) else data
        return Entry.model_validate(payload)

    def update_individual(
        self,
        entry_id: Union[int, str],
        field_type: str,
        value: Any,
    ) -> Dict[str, Any]:
        """Update an individual entry.

        PUT /individuals/{id}/{type}/{value}
        """
        return self._request("PUT", f"/individuals/{entry_id}/{field_type}/{value}")

    def delete_individual(self, entry_id: Union[int, str]) -> Dict[str, Any]:
        """Delete an individual entry.

        DELETE /individuals/{id}
        """
        return self._request("DELETE", f"/individuals/{entry_id}")

    def get_groups(
        self,
        teacher_id: Optional[Union[int, str]] = None,
        student_id: Optional[Union[int, str]] = None,
        opt: Optional[str] = None,
    ) -> List[Entry]:
        """Retrieve group entries.

        GET /groups
        """
        params: Dict[str, Any] = {}
        if teacher_id is not None:
            params["teacherid"] = teacher_id
        if student_id is not None:
            params["studentid"] = student_id
        if opt:
            params["opt"] = opt
        data = self._request("GET", "/groups", params=params or None)
        items = self._extract_list(data, "groups", "entries")
        return [Entry.model_validate(item) for item in items]

    def get_group(self, entry_id: Union[int, str]) -> Entry:
        """Retrieve a group entry by ID.

        GET /groups/{id}
        """
        data = self._request("GET", f"/groups/{entry_id}")
        payload = data.get("group", data.get("entry", data)) if isinstance(data, dict) else data
        return Entry.model_validate(payload)

    def update_group(
        self,
        entry_id: Union[int, str],
        field_type: str,
        value: Any,
    ) -> Dict[str, Any]:
        """Update a group entry.

        PUT /groups/{id}/{type}/{value}
        """
        return self._request("PUT", f"/groups/{entry_id}/{field_type}/{value}")

    def delete_group(self, entry_id: Union[int, str]) -> Dict[str, Any]:
        """Delete a group entry.

        DELETE /groups/{id}
        """
        return self._request("DELETE", f"/groups/{entry_id}")

    # -------------------------------------------------------------------------
    # Files & Downloads
    # -------------------------------------------------------------------------

    def get_files(self, opt: Optional[str] = None) -> List[FileItem]:
        """Retrieve list of files (certificates, IDs, photoIds, musics).

        GET /files
        """
        params = {"opt": opt} if opt else None
        data = self._request("GET", "/files", params=params)
        items = self._extract_list(data, "files")
        return [FileItem.model_validate(item) for item in items]

    def get_file(self, file_id: Union[int, str], opt: Optional[str] = None) -> FileItem:
        """Retrieve file metadata by ID.

        GET /files/{id}
        """
        params = {"opt": opt} if opt else None
        data = self._request("GET", f"/files/{file_id}", params=params)
        payload = data.get("file", data) if isinstance(data, dict) else data
        return FileItem.model_validate(payload)

    def download_file(
        self,
        file_id: Union[int, str],
        destination_path: Optional[Union[str, Path]] = None,
    ) -> bytes:
        """Download binary content of a file identified by its ID.

        GET /Download/{id}
        """
        url = f"{self.base_url}/Download/{file_id}"
        headers = self._get_auth_headers()
        try:
            response = self.session.get(
                url,
                headers=headers,
                timeout=self.timeout,
                verify=self.verify_ssl,
            )
        except requests.RequestException as exc:
            raise CNDConnectionError(f"Failed to download file from {url}: {exc}") from exc

        if response.status_code >= 400:
            self._handle_response(response)

        content = response.content
        if destination_path:
            path = Path(destination_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)

        return content

    def delete_file(
        self,
        file_id: Union[int, str],
        file_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Delete a file by ID (and optional type).

        DELETE /files/{id} or DELETE /files/{id}/{type}
        """
        if file_type:
            path = f"/files/{file_id}/{file_type}"
        else:
            path = f"/files/{file_id}"
        return self._request("DELETE", path)

    # -------------------------------------------------------------------------
    # Internal Request Helpers
    # -------------------------------------------------------------------------

    def _get_auth_headers(self) -> Dict[str, str]:
        """Generate authentication headers."""
        headers: Dict[str, str] = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
            headers["access_token"] = self.token
        return headers

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        json: Optional[Any] = None,
    ) -> Any:
        """Perform an HTTP request with authentication and error handling."""
        url = f"{self.base_url}{path}"
        headers = self._get_auth_headers()

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=json,
                headers=headers,
                timeout=self.timeout,
                verify=self.verify_ssl,
            )
        except requests.RequestException as exc:
            raise CNDConnectionError(f"Request failed: {method} {url}: {exc}") from exc

        return self._handle_response(response)

    def _handle_response(self, response: requests.Response) -> Any:
        """Process HTTP response, checking for errors."""
        content_type = response.headers.get("Content-Type", "")
        data: Any = None

        if "application/json" in content_type:
            try:
                data = response.json()
            except Exception:
                data = response.text
        else:
            data = response.text

        status = response.status_code

        # Check for error status codes
        if status in (401, 403):
            error_msg = self._extract_error_message(data) or "Authentication failed (401 Unauthorized)."
            raise CNDAuthenticationError(error_msg, status_code=status, response_data=data)

        if status == 404:
            error_msg = self._extract_error_message(data) or "Resource not found (404)."
            raise CNDNotFoundError(error_msg, status_code=status, response_data=data)

        if status >= 400:
            error_msg = self._extract_error_message(data) or f"API error with status {status}"
            raise CNDAPIError(error_msg, status_code=status, response_data=data)

        # Check for logical error in 200 responses where error key is populated
        if isinstance(data, dict):
            error_obj = data.get("error")
            if isinstance(error_obj, dict) and (error_obj.get("type") or error_obj.get("description")):
                if data.get("statusCode", 200) != 200:
                    error_msg = f"{error_obj.get('type')}: {error_obj.get('description')}"
                    raise CNDAPIError(error_msg, status_code=data.get("statusCode"), response_data=data)

        return data

    @staticmethod
    def _extract_error_message(data: Any) -> Optional[str]:
        """Extract a readable error message from response data."""
        if isinstance(data, dict):
            if "statusMessage" in data and data["statusMessage"]:
                return str(data["statusMessage"])
            if "error" in data:
                err = data["error"]
                if isinstance(err, dict):
                    err_type = err.get("type") or ""
                    err_desc = err.get("description") or ""
                    if err_type or err_desc:
                        return f"{err_type}: {err_desc}".strip(": ")
                elif isinstance(err, str):
                    return err
            if "message" in data:
                return str(data["message"])
        elif isinstance(data, str) and data:
            return data[:200]
        return None

    @staticmethod
    def _extract_list(data: Any, *keys: str) -> List[Any]:
        """Extract a list of records from various response formats."""
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            for key in keys:
                if key in data and isinstance(data[key], list):
                    return data[key]
            # Search for any list in values
            for val in data.values():
                if isinstance(val, list):
                    return val
        return []
