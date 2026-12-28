// 저장소의 정적 페이지를 .site 폴더로 모은다. 원본 파일은 바꾸지 않는다.
import { execFileSync } from 'node:child_process'
import { cp, mkdir, readFile, readdir, rm, writeFile } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const out = path.join(root, '.site')

// 그대로 복사하지 않는 폴더. VC-Original은 React 소스라 아래에서 따로 빌드한다.
const EXCLUDE = new Set(['deploy', 'node_modules', 'VC-Original', 'Backend-Demo/backend'])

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

// VC-Original-HTML은 도메인 루트에서 열리는 것을 전제로 /assets 같은 절대 경로를 쓴다.
const prefix = '/VC-Original-HTML'
for (const file of await readdir(out + prefix, { recursive: true })) {
  if (!/\.(html|js|css)$/.test(file)) continue
  const full = path.join(out + prefix, file)
  const before = await readFile(full, 'utf8')
  const after = before
    .replace(/(["'`(])\/(assets|guide|front|index\.html)(?=[/"'`?#)])/g, `$1${prefix}/$2`)
    .replaceAll("currentPath === '/'", "currentPath.endsWith('/')")
  if (after !== before) await writeFile(full, after)
}

const react = path.join(root, 'VC-Original')
const run = (cmd, ...args) => execFileSync(cmd, args, { cwd: react, stdio: 'inherit' })
run('npm', 'ci', '--no-audit', '--no-fund')
run('npx', 'vite', 'build', '--base=/VC-Original/', `--outDir=${path.join(out, 'VC-Original')}`)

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
  await writeFile(full, bare.replace('</head>', () => `${ICONS}\n</head>`))
}

// 검색엔진 제외. 새로 추가되는 페이지와 파일에도 모두 적용된다.
// robots.txt로 크롤링을 막으면 검색엔진이 이 헤더를 읽지 못하므로 만들지 않는다.
await writeFile(path.join(out, '_headers'), '/*\n  X-Robots-Tag: noindex, nofollow\n')
