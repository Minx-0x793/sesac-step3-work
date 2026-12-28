# 버추얼 아이돌 챗봇 API 명세

[브라우저에서 예시 보기](api-spec.html) · 라우터 6개 · 기능 11개

기본 주소는 `http://127.0.0.1:8000`이다. 경로 번호는 양의 정수이며 요청 본문은 JSON이다. 날짜와 시각은 한국 기준이다.

회원 전용 요청에는 `Authorization: Bearer <로그인 토큰>`을 보낸다. 서버가 회원과 역할을 식별한다. 비밀번호와 해시는 응답에 포함하지 않는다. 오류 본문의 `detail`은 메시지 또는 422 검증 오류 목록이다.

표에서 int는 정수, str은 문자열, []는 목록을 뜻한다. 사진 주소는 브라우저에서 열 수 있다.

## 아이돌 · `app/api/idols.py`

목록과 프로필을 조회한다.

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/idols` | 아이돌 목록 보기 | 누구나 | 요청 값 없음. 번호순으로 모든 아이돌의 번호, 이름, 사진 주소를 돌려준다. | `[{idol_number: int, name: str, image_url: str}]` | 200 목록 조회 성공 |
| GET | `/idols/{idol_number}` | 프로필과 사진 주소 보기 | 누구나 | 경로의 idol_number로 한 명을 선택한다. image_url은 브라우저에서 열 수 있는 주소다. | `{idol_number: int, name: str, age: int, personality: str, speaking_style: str, world: str, look: str, likes: [str], catchphrase: str, image_url: str}` | 200 프로필 조회 성공<br>404 해당 아이돌이 없음<br>422 경로 번호가 양의 정수가 아님 |

## 일정 · `app/api/schedules.py`

공개 일정은 아이돌과 월로 좁혀 볼 수 있다.

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/schedules` | 일정 목록 보기 | 누구나 | 쿼리 idol_number(양의 정수), month(YYYY-MM)는 둘 다 선택 사항이다. 생략하면 전체, 함께 쓰면 두 조건을 모두 만족하는 일정만 시작 시각순으로 반환한다. | `[{schedule_number: int, idol_number: int, title: str, kind: str, starts_at: str}]` | 200 조회 성공. 일치하는 일정이 없으면 []<br>422 잘못된 번호 또는 월 형식·범위 오류(1월, 2027-13 등) |

## 회원 · `app/api/auth.py`

가입과 로그인, 현재 사용자 확인을 한곳에 둔다.

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/auth/signup` | 팬으로 가입하기 | 누구나 | `{login_id: str, password: str, nickname: str}`<br>login_id, password, nickname은 필수 문자열이다. 공백뿐인 값은 거절한다. 역할은 서버가 fan으로 지정하며 role 입력은 허용하지 않는다. | `{nickname: str, role: str}` | 201 팬 계정 생성<br>409 이미 사용 중인 아이디<br>422 필수 값 누락, 빈 값, 잘못된 형식 또는 역할 지정 |
| POST | `/auth/login` | 로그인하고 토큰 받기 | 누구나 | `{login_id: str, password: str}`<br>login_id와 password를 JSON 문자열로 보낸다. 응답의 access_token을 이후 요청 헤더에 넣는다. | `{access_token: str, token_type: str}` | 200 로그인 성공<br>401 아이디 또는 비밀번호 불일치<br>422 필수 값 누락, 빈 값 또는 형식 오류 |
| GET | `/auth/me` | 내 닉네임과 역할 보기 | 로그인한 회원 | 토큰으로 회원을 식별한다. role은 fan 또는 manager다. | `{nickname: str, role: str}` | 200 내 정보 조회 성공<br>401 토큰이 없거나 유효하지 않거나 만료됨 |

## 대화 · `app/api/chats.py`

같은 주소에서 POST로 메시지를 보내고 GET으로 내 대화를 읽는다.

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/chats/{idol_number}` | 메시지 보내기 | 로그인한 회원 | `{message: str}`<br>경로로 대화 상대를 정한다. message는 공백을 제외하고 한 글자 이상인 문자열이다. 유효성 및 아이돌 존재 여부를 먼저 확인하고 에이전트를 호출한다. 사진이 없으면 photo_url은 null이다. | `{reply: str, photo_url: str 또는 null}` | 200 답변 및 대화 저장 성공. 캐릭터의 거절도 정상 답변<br>401 토큰이 없거나 유효하지 않거나 만료됨<br>404 해당 아이돌이 없음<br>422 번호 오류, message 누락·형식 오류 또는 공백뿐인 메시지 |
| GET | `/chats/{idol_number}` | 이전 대화와 사진 보기 | 로그인한 회원 | 로그인한 회원이 해당 아이돌과 나눈 대화만 오래된 순으로 반환한다. 한 항목은 질문과 답변 한 쌍이다. 사진이 없는 항목의 photo_url은 null이다. | `[{message: str, reply: str, photo_url: str 또는 null}]` | 200 조회 성공. 대화가 없으면 []<br>401 토큰이 없거나 유효하지 않거나 만료됨<br>404 해당 아이돌이 없음<br>422 경로 번호가 양의 정수가 아님 |

## 메모 · `app/api/memories.py`

내 메모만 조회하고 삭제한다.

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| GET | `/memories` | 내 메모 보기 | 로그인한 회원 | 선택 쿼리 idol_number로 아이돌을 거른다. 생략하면 모든 아이돌이 나에게 남긴 메모를 반환한다. 각 메모에는 삭제에 쓸 고유 번호가 있다. | `[{memory_number: int, idol_number: int, content: str}]` | 200 목록 조회 성공. 결과가 없으면 []<br>401 토큰이 없거나 유효하지 않거나 만료됨<br>422 idol_number가 양의 정수가 아님 |
| DELETE | `/memories/{memory_number}` | 내 메모 한 건 삭제하기 | 로그인한 회원 | 경로로 메모를 선택한다. 로그인한 회원의 소유인지 확인한 뒤 삭제한다. 다른 회원의 메모는 존재 여부도 공개하지 않는다. | 본문 없음 | 204 삭제 성공. 응답 본문 없음<br>401 토큰이 없거나 유효하지 않거나 만료됨<br>404 없는 메모 또는 다른 회원의 메모<br>422 경로 번호가 양의 정수가 아님 |

## 매니저 · `app/api/manager.py`

라우터 전체에서 매니저 권한을 검사한다.

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 | 응답 | 상태 코드 |
|---|---|---|---|---|---|---|
| POST | `/manager/schedules` | 일정 등록하기 | 매니저 전용 | `{idol_number: int, title: str, kind: str, starts_at: str}`<br>idol_number는 양의 정수, title과 kind는 빈칸이 아닌 문자열이다. starts_at은 한국 시각 YYYY-MM-DDTHH:mm 형식의 실제 날짜와 시간이다. 네 값 모두 필수다. | `{schedule_number: int, idol_number: int, title: str, kind: str, starts_at: str}` | 201 일정 생성. 공개 일정 목록에 반영<br>401 토큰이 없거나 유효하지 않거나 만료됨<br>403 팬 계정으로 등록 시도<br>404 해당 아이돌이 없음<br>409 같은 아이돌의 같은 시작 시각에 일정이 존재함<br>422 필수 값 누락, 빈 값, 잘못된 번호·날짜·시각(예: 내일) |
