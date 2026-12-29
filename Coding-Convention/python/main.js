const curriculumData = [
  {
    id: 'step-1',
    title: '1단계: 로컬 환경 구성',
    navTitle: '1. 로컬 셋업 (사전 준비)',
    icon: 'terminal',
    content: `
      <h1 class="step-title">1단계: 완벽한 파이썬 환경 셋업 가이드</h1>
      <p>파이썬 코드를 작성하기 전에, 시스템 전역 환경과 프로젝트 환경을 분리하는 것이 가장 중요합니다. 이 단계를 소홀히 하면 나중에 패키지 충돌 지옥(Dependency Hell)에 빠지게 됩니다.</p>
      
      <h2>Step 1-1. Python 설치하기</h2>
      <p>시스템에 기본 파이썬을 설치합니다. Mac의 경우 Homebrew를 사용하는 것이 좋습니다.</p>
      ${createCodeBlock('bash', 'brew install python', 'Terminal')}
      
      <h2>Step 1-2. VS Code 및 확장 프로그램 설치</h2>
      <ol>
        <li>VS Code를 설치하고 실행합니다.</li>
        <li>확장 탭(Extensions)에서 <strong>Python</strong> (Microsoft 제공) 및 <strong>Pylance</strong>를 설치합니다.</li>
      </ol>
    `
  },
  {
    id: 'step-2',
    title: '2단계: 가상 환경(Virtual Environment) 세팅',
    navTitle: '2. 가상 환경 구축',
    icon: 'box',
    content: `
      <h1 class="step-title">2단계: 프로젝트별 독립된 방(venv) 만들기</h1>
      <p>파이썬은 프로젝트마다 필요한 패키지 버전이 다를 수 있습니다. 따라서 각 프로젝트 폴더 안에 <strong>가상 환경(venv)</strong>을 만드는 것이 국룰입니다.</p>
      
      <h2>Step 2-1. 프로젝트 폴더 생성 및 venv 만들기</h2>
      ${createCodeBlock('bash', 'mkdir my-python-project\ncd my-python-project\npython -m venv venv', 'Terminal')}
      <p>위 명령어를 실행하면 폴더 안에 <code>venv</code>라는 디렉토리가 생성됩니다. 이곳이 격리된 파이썬 환경입니다.</p>

      <h2>Step 2-2. 가상 환경 활성화(Activate)</h2>
      <p>가상 환경을 사용하려면 항상 '활성화'를 먼저 해줘야 합니다.</p>
      ${createCodeBlock('bash', '# Mac / Linux\nsource venv/bin/activate\n\n# Windows (명령 프롬프트)\nvenv\\Scripts\\activate\n\n# Windows (PowerShell)\nvenv\\Scripts\\Activate.ps1', 'Terminal')}
      <p>활성화가 되면 터미널 줄 맨 앞에 <code>(venv)</code>라는 글자가 나타납니다.</p>
    `
  },
  {
    id: 'step-3',
    title: '3단계: 패키지 설치 및 관리',
    navTitle: '3. 패키지 의존성 관리',
    icon: 'package',
    content: `
      <h1 class="step-title">3단계: 필요한 라이브러리 설치하기 (pip)</h1>
      <p>가상 환경이 활성화된 상태에서 외부 패키지를 설치하고, 이를 팀원들과 공유하는 방법을 알아봅니다.</p>
      
      <h2>Step 3-1. 패키지 설치</h2>
      <p>예를 들어, 웹 크롤링에 필요한 requests 라이브러리를 설치해 봅니다.</p>
      ${createCodeBlock('bash', 'pip install requests', 'Terminal')}

      <h2>Step 3-2. 요구사항(requirements.txt) 저장하기</h2>
      <p>내가 현재 가상 환경에 설치한 패키지 목록을 파일로 저장해두어야, 다른 사람이나 서버에서도 똑같이 설치할 수 있습니다.</p>
      ${createCodeBlock('bash', 'pip freeze > requirements.txt', 'Terminal')}

      <h2>Step 3-3. 깃허브 무시 목록(.gitignore) 작성</h2>
      <p>가상 환경 폴더(venv)는 용량이 크고 내 PC에 종속적이므로 절대로 깃허브에 올리면 안 됩니다.</p>
      ${createCodeBlock('bash', '# .gitignore\nvenv/\n__pycache__/\n*.pyc\n.env', '.gitignore')}
    `
  },
  {
    id: 'step-4',
    title: '4단계: 첫 스크립트 실행',
    navTitle: '4. 스크립트 실행 및 테스트',
    icon: 'play',
    content: `
      <h1 class="step-title">4단계: Hello Python 월드</h1>
      <p>모든 준비가 끝났습니다! 이제 코드를 작성하고 실행해 볼 차례입니다.</p>
      
      <h2>Step 4-1. main.py 작성</h2>
      <p><code>main.py</code> 파일을 생성하고 아래 코드를 작성합니다.</p>
      ${createCodeBlock('python', 'import requests\n\nresponse = requests.get("https://api.github.com")\nif response.status_code == 200:\n    print("GitHub API 연결 성공!")\nelse:\n    print("연결 실패...")', 'main.py')}

      <h2>Step 4-2. 스크립트 실행</h2>
      <p>터미널(가상 환경 활성화 상태)에서 스크립트를 실행합니다.</p>
      ${createCodeBlock('bash', 'python main.py', 'Terminal')}
    `
  }
];

const aiCurriculumData = [
  {
    id: 'ai-step-1',
    title: 'AI로 파이썬 시작하기: 환경 에러 해결',
    navTitle: '1. 에러 디버깅 프롬프트',
    icon: 'bug',
    content: `
      <h1 class="step-title">1단계: 환경 설정 및 에러 디버깅</h1>
      <p>파이썬을 시작할 때 가장 많이 겪는 가상 환경 문제나 패키지 충돌 에러를 AI(ChatGPT, Cursor)를 통해 해결하는 방법입니다.</p>
      
      <h2>에러 발생 시 프롬프트 템플릿</h2>
      <p>에러가 나면 단순히 "안 돼"라고 하지 말고, <strong>상황, 명령어, 에러 로그</strong>를 모두 제공해야 합니다.</p>
      ${createCodeBlock('markdown', "[상황]\nMac에서 `source venv/bin/activate`를 했는데 (venv)가 안 뜹니다.\n\n[실행한 명령어]\npython -m venv venv\nsource venv/bin/activate\n\n[발생한 에러 로그]\n그런 파일이나 디렉터리가 없습니다 (No such file or directory)\n\n[요청사항]\n무엇이 잘못되었고, 어떻게 해결해야 하는지 스텝 바이 스텝으로 알려줘.", 'AI Prompt')}
    `
  },
  {
    id: 'ai-step-2',
    title: 'AI로 파이썬 시작하기: 스크립트 뼈대 짜기',
    navTitle: '2. 스크립트 뼈대 프롬프트',
    icon: 'code',
    content: `
      <h1 class="step-title">2단계: 원하는 기능 스크립트로 짜기</h1>
      <p>파이썬은 "무언가를 자동화"하거나 "데이터를 가져올 때" 많이 쓰입니다. AI에게 파이썬 코드를 요구할 때는 <strong>목적과 필요한 라이브러리</strong>를 명시하는 것이 좋습니다.</p>
      
      <h2>기능 구현 요청 프롬프트 템플릿</h2>
      ${createCodeBlock('markdown', "[목표]\n네이버 뉴스 메인 페이지에서 헤드라인 기사 제목들을 크롤링해서 콘솔에 출력하는 파이썬 스크립트를 짜줘.\n\n[요구사항]\n- BeautifulSoup4(bs4)와 requests 라이브러리를 사용해줘.\n- 에러 처리를 위한 try-except 구문을 포함해줘.\n- 크롤링 대상 URL: https://news.naver.com\n- 필요한 패키지 설치 명령어(pip install ...)도 코드 맨 위에 주석으로 달아줘.", 'AI Prompt')}
    `
  }
];

// Content Sections
const contentContainers = {
  overview: `
    <div class="view-section">
      <div class="section-header">
        <h3>아키텍처 및 환경 개요</h3>
        <p class="text-muted">파이썬 개발을 위한 표준 로컬 환경 셋업 구조입니다.</p>
      </div>
      <div class="card">
        <h4 style="margin-bottom: 1rem; color: var(--accent-color);">표준 파이썬 프로젝트 구조</h4>
        ${createCodeBlock('text', `my-python-project/
├── venv/                 # 가상 환경 폴더 (절대 git에 올리지 않음)
├── main.py               # 메인 실행 스크립트
├── requirements.txt      # 패키지 의존성 목록
├── .gitignore            # Git 무시 파일 목록
└── README.md             # 프로젝트 설명 파일`)}
        
        <div style="margin-top: 2rem;">
          <h4>💡 핵심 원칙</h4>
          <ul style="margin-top: 1rem; padding-left: 1.5rem; color: var(--text-muted); line-height: 1.8;">
            <li><strong>Global 오염 금지</strong>: 시스템 전역(OS) 파이썬 환경에는 절대 패키지를 설치하지 않습니다.</li>
            <li><strong>프로젝트별 격리</strong>: 모든 프로젝트는 <code>venv</code>를 통해 독립된 환경을 가집니다.</li>
            <li><strong>재현성(Reproducibility)</strong>: 항상 <code>requirements.txt</code>를 관리하여 누가 실행해도 똑같은 환경을 구성할 수 있게 합니다.</li>
          </ul>
        </div>
      </div>
    </div>
  `,
  workflow: `
    <div class="view-section">
      <div class="section-header">
        <h3>전체 워크플로우</h3>
        <p class="text-muted">새로운 파이썬 프로젝트를 시작할 때 거치는 일련의 과정입니다.</p>
      </div>
      
      <div class="workflow-container">
        
        <!-- Step 1 -->
        <div class="workflow-step">
          <h3><div class="step-number">1</div> Initialize (초기화)</h3>
          <div class="workflow-desc">
            <p><span class="workflow-badge">Setup</span> <strong>프로젝트 폴더 생성 및 가상환경 세팅</strong></p>
            <p>프로젝트 폴더 생성 후 <code>python -m venv venv</code> 명령어를 실행하여 독립된 파이썬 실행 환경을 만듭니다.</p>
          </div>
        </div>
        
        <div class="workflow-arrow"><i data-lucide="arrow-down"></i></div>
        
        <!-- Step 2 -->
        <div class="workflow-step">
          <h3><div class="step-number">2</div> Activate (활성화)</h3>
          <div class="workflow-desc">
            <p><span class="workflow-badge">Terminal</span> <strong>가상 환경(venv) 진입</strong></p>
            <p>터미널에서 <code>source venv/bin/activate</code>를 입력하여 가상 환경을 켭니다. 프롬프트 앞에 <code>(venv)</code>가 나타나는지 반드시 확인해야 합니다.</p>
          </div>
        </div>
        
        <div class="workflow-arrow"><i data-lucide="arrow-down"></i></div>
        
        <!-- Step 3 -->
        <div class="workflow-step">
          <h3><div class="step-number">3</div> Install & Save (설치 및 저장)</h3>
          <div class="workflow-desc">
            <p><span class="workflow-badge">Package</span> <strong>라이브러리 설치 및 의존성 기록</strong></p>
            <p><code>pip install</code>로 필요한 패키지를 설치한 뒤, <code>pip freeze > requirements.txt</code>를 실행하여 현재 환경의 패키지 목록을 파일로 고정시킵니다.</p>
          </div>
        </div>
        
        <div class="workflow-arrow"><i data-lucide="arrow-down"></i></div>

        <!-- Step 4 -->
        <div class="workflow-step">
          <h3><div class="step-number">4</div> Code & Run (개발 및 실행)</h3>
          <div class="workflow-desc">
            <p><span class="workflow-badge">Dev</span> <strong>스크립트(로직) 작성 및 테스트</strong></p>
            <p>웹의 <code>.js</code> 파일처럼 파이썬의 실질적 핵심 로직이 담기는 <code>main.py</code>를 작성하고, 터미널에서 <code>python main.py</code> 명령어로 실행합니다.</p>
          </div>
        </div>
        
        <div class="workflow-arrow"><i data-lucide="arrow-down"></i></div>

        <!-- Step 5 -->
        <div class="workflow-step">
          <h3><div class="step-number">5</div> Check Results (결과 확인)</h3>
          <div class="workflow-desc">
            <p><span class="workflow-badge">Output</span> <strong>무엇을 만들고 어디서 확인하는가?</strong></p>
            <p>웹(HTML)과 달리 파이썬은 기본적으로 화면이 없습니다. 목적에 따라 결과물 확인 장소가 다릅니다.</p>
            <ul style="margin-top: 10px; color: var(--text-muted); font-size: 0.95rem; line-height: 1.6;">
              <li><strong>1. 터미널(CLI):</strong> 가장 기본. <code>print()</code> 결과나 에러 로그를 VS Code 하단의 까만 터미널 창 텍스트로 즉시 확인합니다.</li>
              <li><strong>2. 파일(File):</strong> 데이터 크롤링/가공 후, 내 폴더에 새롭게 생성된 <code>.csv</code>, <code>.json</code>, <code>.png</code> 파일을 열어 결과물을 확인합니다.</li>
              <li><strong>3. 웹 브라우저(Web):</strong> API나 웹 백엔드(예: FastAPI)를 만들었을 경우, 터미널은 서버를 띄워두는 용도로만 쓰고 결과는 크롬 브라우저(<code>http://localhost:8000</code>)에서 확인합니다.</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  `,
  practical: '', 
  ai: ''
};

// Helper: 코드 블록 생성 (PrismJS 호환)
function createCodeBlock(language, code, title = '') {
  const titleHtml = title ? `<div class="code-title">${title}</div>` : '';
  return `
    <div class="code-block-wrapper">
      ${titleHtml}
      <pre><code class="language-${language}">${escapeHtml(code)}</code></pre>
    </div>
  `;
}

// Helper: HTML 특수문자 이스케이프
function escapeHtml(unsafe) {
  return unsafe
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

// Initialize Application
document.addEventListener('DOMContentLoaded', () => {
  const tabBtns = document.querySelectorAll('.tab-btn');
  const mainContent = document.getElementById('content-container');
  const sidebarMenu = document.getElementById('nav-menu');
  const mobileMenuBtn = document.getElementById('mobile-menu-btn');
  const sidebar = document.getElementById('sidebar');

  let currentTab = 'overview';
  let currentStepId = curriculumData[0].id;
  let currentAiStepId = aiCurriculumData[0].id;

  lucide.createIcons();

  // Mobile menu toggle
  mobileMenuBtn.addEventListener('click', () => {
    sidebar.classList.toggle('active');
  });

  // 탭 클릭 이벤트
  tabBtns.forEach(btn => {
    btn.addEventListener('click', (e) => {
      // 메뉴 토글 시 사이드바 닫기 (모바일)
      if(window.innerWidth <= 768) sidebar.classList.remove('active');
      
      tabBtns.forEach(b => b.classList.remove('active'));
      const target = e.currentTarget;
      target.classList.add('active');
      
      currentTab = target.dataset.tab;
      renderApp();
    });
  });

  function renderApp() {
    renderSidebar();
    renderContent();
    setTimeout(() => {
      Prism.highlightAll();
      lucide.createIcons();
    }, 0);
  }

  function renderSidebar() {
    sidebarMenu.innerHTML = '';
    
    if (currentTab === 'practical') {
      curriculumData.forEach(step => {
        const a = document.createElement('a');
        a.href = '#';
        a.className = `nav-item ${currentStepId === step.id ? 'active' : ''}`;
        a.innerHTML = `<i data-lucide="${step.icon}"></i> ${step.navTitle}`;
        a.addEventListener('click', (e) => {
          e.preventDefault();
          currentStepId = step.id;
          if(window.innerWidth <= 768) sidebar.classList.remove('active');
          renderApp();
        });
        sidebarMenu.appendChild(a);
      });
    } else if (currentTab === 'ai') {
      aiCurriculumData.forEach(step => {
        const a = document.createElement('a');
        a.href = '#';
        a.className = `nav-item ${currentAiStepId === step.id ? 'active' : ''}`;
        a.innerHTML = `<i data-lucide="${step.icon}"></i> ${step.navTitle}`;
        a.addEventListener('click', (e) => {
          e.preventDefault();
          currentAiStepId = step.id;
          if(window.innerWidth <= 768) sidebar.classList.remove('active');
          renderApp();
        });
        sidebarMenu.appendChild(a);
      });
    } else {
      sidebarMenu.innerHTML = `<div style="padding: 1rem; color: var(--text-muted); font-size: 0.9rem;">${currentTab === 'overview' ? '아키텍처 개요' : '전체 워크플로우'} 안내 화면입니다. 상단 탭을 통해 커리큘럼으로 이동하세요.</div>`;
    }
  }

  function renderContent() {
    if (currentTab === 'overview' || currentTab === 'workflow') {
      mainContent.innerHTML = contentContainers[currentTab];
    } else if (currentTab === 'practical') {
      const stepData = curriculumData.find(s => s.id === currentStepId);
      if(stepData) {
        mainContent.innerHTML = `<div class="view-section">${stepData.content}</div>`;
      }
    } else if (currentTab === 'ai') {
      const stepData = aiCurriculumData.find(s => s.id === currentAiStepId);
      if(stepData) {
        mainContent.innerHTML = `<div class="view-section">${stepData.content}</div>`;
      }
    }
  }

  // Initial render
  renderApp();
});
