// 파일과 일치하지 않는 요청만 여기로 온다. 파일 응답의 헤더는 _headers가 붙인다.
const NOINDEX = { 'X-Robots-Tag': 'noindex, nofollow' }
const REACT_APP = '/VC-Original/'

export default {
  async fetch(request, env) {
    const url = new URL(request.url)
    const get = (pathname) => env.ASSETS.fetch(new Request(new URL(pathname, url), request))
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
