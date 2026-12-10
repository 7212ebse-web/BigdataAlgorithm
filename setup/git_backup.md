# GitHub 백업 · 업데이트 · 복원 (실습 정리)

## 백업: 로컬 → 원격 (최초 1회)

```bash
cd ~/prj/tetris
git config --global user.name  "이름"
git config --global user.email "학교메일@ac.kr"
git init
# .gitignore 작성 (.venv/, __pycache__/, *.pyc, .env, data/, *.db 등)
git add .
git commit -m "Initial commit: tetris SPA"
git branch -M main
git remote add origin git@github.com:계정/tetris.git
git push -u origin main
```

GitHub에서 저장소를 만들 때 README, .gitignore, license는 만들지 않습니다 (로컬과 충돌 방지).

## 업데이트: 수정한 파일 올리기

```bash
git remote -v           # origin 등록 확인
git status              # .env 등 불필요한 파일이 없는지 확인
git add .
git commit -m "tetris SPA v2"
git push
```

push가 거부되면 (원격에 로컬에 없는 커밋이 있을 때):

```bash
git pull --rebase origin main && git push        # 합쳐서 올리기
git push --force-with-lease origin main          # 원격을 로컬 상태로 덮어쓰기 (주의)
```

## 복원: 원격 → 로컬

```bash
cd ~/prj
rm -rf tetris                                    # .env 등 로컬 전용 파일은 먼저 백업
git clone git@github.com:계정/tetris.git
cd tetris && git status && git remote -v
uv sync                                          # pyproject.toml / uv.lock 기준 환경 복원
cp .env.example .env && chmod 600 .env           # .env는 복원되지 않으므로 직접 작성
uv run tetris --host 127.0.0.1 --port 8000
```

## 인증 방식

| 방식 | 설정 | 비고 |
|---|---|---|
| SSH 키 | `ssh-keygen -t ed25519` → 공개키를 GitHub Settings > SSH and GPG keys에 등록 | 만료 없음, 수업 권장 |
| gh CLI | `gh auth login` → 브라우저에서 8자리 코드 입력 | 설정이 가장 빠름 |
| PAT | Developer settings에서 토큰 발급 | 만료·분실 관리가 불편 |
