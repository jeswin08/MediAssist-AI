const apiBaseUrl = import.meta.env.VITE_API_URL.replace(/\/+$/, '')

export async function apiGet<TResponse>(path: string): Promise<TResponse> {
  const response = await fetch(`${apiBaseUrl}${path}`)

  if (!response.ok) {
    throw new Error(`API request failed with status ${response.status}`)
  }

  return (await response.json()) as TResponse
}
