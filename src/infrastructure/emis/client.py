import aiohttp
import asyncio

from src.domain.mark import Mark, MarkType
from src.domain.subject import Subject
from src.infrastructure.emis.exceptions import EMISAuthError, EMISRequestError


class EMISClient:
    """Client to EMIS API."""

    def __init__(
            self,
            base_url: str = "https://emis.edu.uz/api/v1/",
            semesters: int = 4,
            concurrency: int = 3,
            request_delay: int = 0.5
    ):
        """Initialize EMIS client."""

        self.base_url = base_url
        self.semaphore = asyncio.Semaphore(concurrency)
        self.request_delay = request_delay # in secs
        self.semesters = semesters

        self.rating_types = {
            "Joriy nazorat": MarkType.JORIY,
            "Oraliq nazorat": MarkType.ORALIQ,
            "Yakuniy nazorat": MarkType.YAKINUY
        }

        self.session = aiohttp.ClientSession()

    async def authed_request(
            self,
            access_token: str,
            method: str,
            url: str,
            data: dict = None,
            headers: dict = None,
            can_retry: bool = False
    ) -> tuple[int, dict | None, str | None]:
        """Request with auto-updating needed auth header and relogging-in"""

        headers = headers or {}
        headers.update({"Authorization": access_token})

        status, data = await self.request(
            method=method,
            url=url,
            data=data,
            headers=headers
        )

        # TODO: refresh if unauthorized
        # if status == 401 and can_retry != False:
        #     new_access_token = self.login(..)
        #     status, data, _ = await self.authed_request(
        #         access_token=new_access_token,
        #         method=method,
        #         url=url,
        #         data=data,
        #         headers=headers,
        #         can_retry = True
        #     )
        #
        #     return status, data, new_access_token
        # elif status != 401:

        # This None is reserved for access refresh
        return status, data, None

    async def request(
            self,
            method: str,
            url: str,
            data: dict = None,
            headers: dict = None
    ) -> tuple[int, dict | None]:
        """Async requesting with syphon (rate-limit)."""

        async with self.semaphore:
            # Delay between requests to avoid rate limiting
            await asyncio.sleep(self.request_delay)

            async with self.session.request(
                    method=method, url=url, headers=headers or {},
                    json=data or {}) as response:
                data = await response.json()
                return response.status, data

    async def login(self, login: str, password: str) -> str | None:
        """Logging-in with the user creds."""

        url = self.base_url + "student-profiles/login/"
        creds = {
            "login": login,
            "password": password
        }

        status, data = await self.request(method="post", url=url, data=creds)

        # unauthorized
        if status == 401:
            raise EMISAuthError()

        # for now, none other responses than 200 are expected
        if status != 200:
            raise EMISRequestError(f"Login endpoint returned HTTP {status}.")

        access_token: str | None = data.get("result").get("access_token")

        return access_token

    # - - - SUBJECTS - - -

    async def get_subjects(self, access_token: str) -> list[Subject]:
        """Listing all student subjects."""

        url = self.base_url + "student-profiles/curriculum/"

        status, data, _ = await self.authed_request(access_token=access_token,
                                                    method="get", url=url)

        api_subjects: list[dict] = data.get("result").get("edu_subject")
        subjects: list[Subject] = []

        for subject in api_subjects:
            subject_id = int(subject["edu_subject_id"])

            subject_name = subject["edu_subject"]["name"]["en"] or subject[
                "edu_subject"]["name"]["ru"] or subject["edu_subject"]["name"]["uz"]

            subjects.append(Subject(
                subject_id=subject_id,
                subject_name=subject_name,
                marks={},
                semesters_ratings={},
                semesters_gpas={}
            ))

        return subjects

    async def get_subjects_with_marks(
            self,
            access_token: str,
            subjects_ids: list[int] = None
    ) -> dict[str, Subject]:
        """Getting the subject list of a student."""

        subjects: list[Subject] = await self.get_subjects(access_token=access_token)
        marked_subjects: dict[str, Subject] = {}

        for subject in subjects:
            subject_id: int = subject.subject_id

            # If subject is either selected, or none other are
            if not subjects_ids or subject_id in subjects_ids:
                marks: dict[str, list[Mark]] = {}
                semesters_ratings: dict[str, int | None] = {}
                semesters_gpas: dict[str, float | None] = {}

                for semester_number in range(1, self.semesters+1):
                    semester_i_rating, gpa, semester_i_marks = \
                        await self.get_subject_marks(
                            access_token=access_token, subject_id=subject_id,
                            semester_number=semester_number
                        )

                    marks[str(semester_number)] = semester_i_marks
                    semesters_ratings[str(semester_number)] = semester_i_rating
                    semesters_gpas[str(semester_number)] = gpa

                subject.marks = marks
                subject.semesters_ratings = semesters_ratings
                subject.semesters_gpas = semesters_gpas

                marked_subjects[str(subject_id)] = subject

        return marked_subjects

    async def get_subject_marks(self, access_token: str, subject_id: int,
                                semester_number: int) -> tuple[int, float, list[Mark]]:
        """Getting subject marks of student by subject id."""

        url = self.base_url + (f"student-profiles/edu-subjects/"
                               f"{subject_id}/ratings/?semester={semester_number}")

        status, data, _ = await self.authed_request(access_token=access_token,
                                                    method="get", url=url)

        result: dict = data.get("result")
        ratings: list[dict] = result.get("ratings") or []
        semester_rating: int | None = result.get("semester_rating") or None

        semester_marks: list[Mark] = []

        gpa_sum = 0

        for rating in ratings:
            type_ = self.rating_types[rating.get("name")].value
            marks = rating.get("dailyRatings")

            ratings_count = 0
            ratings_sum = 0
            for mark in marks:
                date = mark.get("class_date")
                mark = int(mark.get("rating"))

                semester_marks.append(Mark(date=date, rating=mark, type=type_))

                ratings_sum += mark
                ratings_count += 1

            gpa_sum += ratings_sum / ratings_count

        # Calculating GPA, which will be in the semester rating
        gpa = gpa_sum / len(ratings) if len(ratings) != 0 else None

        return semester_rating, gpa, semester_marks
