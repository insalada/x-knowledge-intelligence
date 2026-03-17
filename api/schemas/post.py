from pydantic import BaseModel


class PostPayload(BaseModel):
    x_id: str
    account_username: str
    content: str
    chunk_text: str
    chunk_index: int
    posted_at: str
    likes: int
    retweets: int
    replies: int


class PostResponse(BaseModel):
    id: str
    payload: PostPayload


class PostsListResponse(BaseModel):
    items: list[PostResponse]
    total: int
    limit: int
