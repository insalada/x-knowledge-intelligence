export interface PostPayload {
  x_id: string
  account_username: string
  content: string
  chunk_text: string
  chunk_index: number
  posted_at: string
  likes: number
  retweets: number
  replies: number
}

export interface PostResponse {
  id: string
  payload: PostPayload
}

export interface PostsListResponse {
  items: PostResponse[]
  total: number
  limit: number
}

export type SortField = 'account_username' | 'content' | 'posted_at'
export type SortDirection = 'asc' | 'desc'
