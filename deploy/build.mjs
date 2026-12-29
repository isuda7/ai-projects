// 저장소의 정적 페이지를 .site 폴더로 모은다. 원본 파일은 바꾸지 않는다.
import { execFileSync } from 'node:child_process'
import { existsSync } from 'node:fs'
import { cp, mkdir, readFile, readdir, rm, writeFile } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const out = path.join(root, '.site')

const REACT = 'Coding-Convention/design-react'
// 그대로 복사하지 않는 폴더. REACT는 소스라 아래에서 따로 빌드한다.
const EXCLUDE = new Set(['deploy', 'node_modules', REACT, 'Coding-Convention/backend-demo/backend'])

await rm(out, { recursive: true, force: true })
await mkdir(out)
for (const entry of await readdir(root, { withFileTypes: true })) {
  const isPage = entry.isDirectory() || entry.name === 'index.html'
  if (!isPage || entry.name.startsWith('.') || EXCLUDE.has(entry.name)) continue
  await cp(path.join(root, entry.name), path.join(out, entry.name), {
    recursive: true,
    filter: (src) => {
      const rel = path.relative(root, src).split(path.sep).join('/')
      const name = path.basename(src)
      return !name.startsWith('.') && name !== 'node_modules' && !EXCLUDE.has(rel)
    },
  })
}

// design-html은 도메인 루트에서 열리는 것을 전제로 /assets 같은 절대 경로를 쓴다.
const prefix = '/Coding-Convention/design-html'
for (const file of await readdir(out + prefix, { recursive: true })) {
  if (!/\.(html|js|css)$/.test(file)) continue
  const full = path.join(out + prefix, file)
  const before = await readFile(full, 'utf8')
  const after = before
    .replace(/(["'`(])\/(assets|guide|front|index\.html)(?=[/"'`?#)])/g, `$1${prefix}/$2`)
    .replaceAll("currentPath === '/'", "currentPath.endsWith('/')")
  if (after !== before) await writeFile(full, after)
}

const react = path.join(root, REACT)
const run = (cmd, ...args) => execFileSync(cmd, args, { cwd: react, stdio: 'inherit' })
run('npm', 'ci', '--no-audit', '--no-fund')
run('npx', 'vite', 'build', `--base=/${REACT}/`, `--outDir=${path.join(out, REACT)}`)

// 홈 화면이 모든 자료의 지도다. 새 폴더를 만들고 홈에 넣지 않으면 여기서 배포를 멈춘다.
const home = await readFile(path.join(root, 'index.html'), 'utf8')
for (const file of await readdir(out, { recursive: true })) {
  const dir = path.dirname(file).split(path.sep).join('/')
  const isMaterial = path.basename(file) === 'index.html' && /^[^/]+(\/[^/]+|\/works\/[^/]+)?$/.test(dir) && dir !== '.'
  if (isMaterial && !home.includes(`href="./${dir}/"`)) throw new Error(`홈 화면(index.html)에 ./${dir}/ 링크가 없습니다.`)
}
const FIELDS = new Map([...home.matchAll(/<section id="([^"]+)" data-folder="([^"]+)">\s*<h2>([^<]+)</g)].map(([, id, folder, name]) => [folder, { id, name }]))

// 옛 주소에서 새 주소로 보낸다. 폴더를 옮기면 moved.txt에 한 줄을 더한다.
const moves = (await readFile(path.join(root, 'deploy/moved.txt'), 'utf8')).split('\n').filter((l) => l && !l.startsWith('#')).map((l) => l.split(/\s+/))
const redirects = moves.flatMap(([from, to]) => from.endsWith('/')
  ? [`${from.slice(0, -1)} ${to} 301`, `${from}* ${to}:splat 301`]
  : [`${from} ${to} 301`])
for (const [folder, { id }] of FIELDS) {
  if (!existsSync(path.join(out, folder, 'index.html'))) redirects.push(`/${folder} /#${id} 302`, `/${folder}/ /#${id} 302`)
}
await writeFile(path.join(out, '_redirects'), redirects.join('\n') + '\n')

// 자기 메뉴에 홈 링크가 없는 페이지에는 왼쪽 아래에 홈으로 가는 단추를 붙인다.
const homeButton = ({ id, name }) => `<a href="/#${id}" style="position:fixed;left:12px;bottom:12px;z-index:9999;display:flex;align-items:center;min-height:44px;padding:0 16px;border:1px solid #fff;border-radius:22px;background:#1d4ed8;color:#fff;font:700 14px/1 sans-serif;text-decoration:none">← 컨벤션 ${name}</a>`

// 파비콘. 사이트의 모든 페이지가 같은 아이콘을 쓴다. 새로 추가되는 페이지에도 적용된다.
await cp(path.join(root, 'deploy/icons'), out, { recursive: true })
const ICONS = [
  '<link rel="icon" href="/favicon.ico" sizes="48x48">',
  '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
  '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
].join('\n')
for (const file of await readdir(out, { recursive: true })) {
  if (!file.endsWith('.html')) continue
  const full = path.join(out, file)
  const html = await readFile(full, 'utf8')
  if (!html.includes('</head>')) continue // 다른 페이지에 끼워 넣는 조각 파일
  const bare = html.replace(/[ \t]*<link\b[^>]*\brel=["'](?:shortcut icon|icon|apple-touch-icon)["'][^>]*>\r?\n?/gi, '')
  const field = FIELDS.get(file.split(path.sep)[0])
  const page = bare.replace('</head>', () => `${ICONS}\n</head>`)
  await writeFile(full, field && !html.includes('class="hub"') ? page.replace('</body>', () => `${homeButton(field)}\n</body>`) : page)
}

// 검색엔진 제외. 새로 추가되는 페이지와 파일에도 모두 적용된다.
// robots.txt로 크롤링을 막으면 검색엔진이 이 헤더를 읽지 못하므로 만들지 않는다.
// md 파일은 글자 형식을 알려 주지 않으면 브라우저에서 한글이 깨진다.
await writeFile(path.join(out, '_headers'), '/*\n  X-Robots-Tag: noindex, nofollow\n/*.md\n  ! Content-Type\n  Content-Type: text/plain; charset=utf-8\n')
