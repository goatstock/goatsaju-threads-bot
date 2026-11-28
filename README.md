# GOAT THREADS 클라우드 자동 게시

PC가 꺼져 있어도 GitHub 서버가 15분마다 고트사주 스레드에 글 1개를 올립니다.

- 글: posts.json (2027 정미년 사주글 1100개, 갑→을→병…→계 순서로 번갈아)
- 링크: goatsaju.com/th/th_a{년월일시분} (게시물마다 새 코드)
- 기록: link_log.txt
- 멈추기: state.json 의 "paused" 를 true 로 / 또는 Actions → threads-auto-post → Disable workflow
- 비밀값(Settings → Secrets → Actions): THREADS_TOKEN(필수), GH_PAT(토큰 자동 연장용)
