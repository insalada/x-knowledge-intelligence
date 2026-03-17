import { useQuery } from '@tanstack/react-query'
import type { PostsListResponse } from '../types/api'
import { POSTS_CACHE_TTL_SECONDS } from '../config'

async function fetchPosts(limit = 100): Promise<PostsListResponse> {
  const res = await fetch(`/posts?limit=${limit}`)
  if (!res.ok) throw new Error(`Failed to fetch posts: ${res.status}`)
  return res.json() as Promise<PostsListResponse>
}

export function usePosts(limit = 100) {
  return useQuery({
    queryKey: ['posts', limit],
    queryFn: () => fetchPosts(limit),
    staleTime: POSTS_CACHE_TTL_SECONDS * 1_000,
    retry: 2,
  })
}
