// 파일과 일치하지 않는 요청만 여기로 온다. 파일 응답의 헤더는 _headers가 붙인다.
const NOINDEX = { 'X-Robots-Tag': 'noindex, nofollow' }
const REACT_APP = '/Coding-Convention/design-react/'

// 정적 파일 서버는 Range 요청에도 파일 전체를 보낸다. Safari는 일부만 받아야 영상과 음악을 재생한다.
async function serveMedia(request, env) {
  const res = await env.ASSETS.fetch(request)
  if (!/^(video|audio)\//.test(res.headers.get('Content-Type') ?? '')) return res
  const headers = new Headers(res.headers)
  headers.set('Accept-Ranges', 'bytes')
  const range = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('Range') ?? '')
  if (request.method !== 'GET' || res.status !== 200 || !range || (!range[1] && !range[2])) {
    return new Response(res.body, { status: res.status, headers })
  }

  const file = await res.arrayBuffer()
  const size = file.byteLength
  // "bytes=-500"은 마지막 500바이트를 뜻한다.
  const start = range[1] ? Number(range[1]) : Math.max(size - Number(range[2]), 0)
  const end = range[1] && range[2] ? Math.min(Number(range[2]), size - 1) : size - 1
  headers.delete('Content-Length')
  if (start > end) {
    headers.set('Content-Range', `bytes */${size}`)
    return new Response(null, { status: 416, headers })
  }
  headers.set('Content-Range', `bytes ${start}-${end}/${size}`)
  return new Response(file.slice(start, end + 1), { status: 206, headers })
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url)
    const get = (pathname) => env.ASSETS.fetch(new Request(new URL(pathname, url), request))
    if (/\/media\/[^/]+$/.test(url.pathname)) {
      const media = await serveMedia(request, env)
      if (media.status !== 404) return media
    }
    const isFolder = url.pathname.endsWith('/')

    // 폴더 주소를 그 폴더의 index.html로 연결한다.
    const index = await get(url.pathname + (isFolder ? 'index.html' : '/index.html'))
    if (index.status !== 404) {
      if (isFolder) return index
      url.pathname += '/'
      return new Response(null, { status: 302, headers: { ...NOINDEX, Location: url.href } })
    }

    // React 앱 안의 화면 주소는 앱이 처리한다.
    if (url.pathname.startsWith(REACT_APP) && !/\.[^/]+$/.test(url.pathname)) {
      return get(REACT_APP + 'index.html')
    }
    return new Response('페이지를 찾을 수 없습니다.', { status: 404, headers: NOINDEX })
  },
}
