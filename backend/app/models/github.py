from pydantic import BaseModel


class PullRequest(BaseModel):
    number: int
    title: str
    description: str


class ChangedFile(BaseModel):
    filename: str
    status: str
    additions: int
    deletions: int
    patch: str | None = None