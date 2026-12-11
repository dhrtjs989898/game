# CAMERA CLUB — Isometric 2D Social World

아이소메트릭 2D 소셜 메타버스 프로토타입입니다. 메인 광장은 `img/cloud_village_plaza.png` 배경 이미지를 사용하며, 캐릭터와 NPC는 별도 아바타 이미지 및 애니메이션 시트를 사용합니다. 카페·카메라 숍·사진관·마이룸·정원은 `img/`의 개별 배경 이미지로 하나의 Canvas 게임 안에서 전환합니다.

## 실행

Python 3 표준 라이브러리만 사용합니다. 프로젝트 폴더에서 서버를 실행합니다.

```bash
py server.py
```

`http://localhost:8000`에 접속하면 별도 시작 페이지 없이 광장에서 게임이 시작됩니다. `server.py`가 웹 파일과 WebSocket 실시간 릴레이를 같은 포트로 제공합니다. 같은 서버 주소로 접속한 플레이어는 위치, 공간, 이모션, 채팅을 공유합니다. 서버에 연결되지 않으면 온라인 플레이어와 공유 채팅을 표시하지 않습니다.

공개 배포에는 HTTPS/WSS 프록시와 인증, 채팅 제한을 추가해야 합니다. 현재 서버는 개발용 릴레이입니다.

공유 링크 미리보기는 `index.html`의 Open Graph 및 Twitter 카드 메타데이터를 사용하며, 대표 이미지는 배포된 `img/cloud_village_plaza.png` 메인 광장 지도입니다.

## 메인 광장 배경 좌표

메인 광장은 `cloud_village_plaza.png`의 실제 장면을 기준으로 이동 영역을 설정합니다.

- 분수: 중앙 원형 광장
- 카메라 상점: 왼쪽 보라 지붕 건물
- 카페: 좌중앙 빨간 지붕 건물
- 마이룸: 오른쪽 분홍 지붕 건물
- 커뮤니티 정원: 오른쪽 아래 장미 아치
- 사진관: 우중앙 보라 지붕 건물

플레이어와 NPC는 배경의 정규화 좌표를 사용합니다. 이동은 광장 길 영역과 장애물 영역으로 제한되며, 클릭 좌표는 카메라 확대·스크롤을 역변환해 목적지로 처리합니다.

## 조작 및 기능

- 방향키 또는 `W A S D`: 광장 길 안에서 이동, 실내 공간에서 타일 이동
- 마우스/터치 클릭: 광장 길 또는 실내 공간 내 이동
- 이동 중 여자·남자·여우는 좌/우 8프레임 투명 시트를 사용합니다. 광장은 등각 좌표를 화면 방향으로 변환해 캐릭터가 이동 방향과 일치하게 바라보고, 실내에서는 좌우·상하 입력에 따라 방향 상태를 갱신합니다. 한 사이클은 기본 0.64초이며 걷는 동안 가벼운 상하 바운스를 더합니다. 이미지가 로드되지 않으면 기존 4프레임/프로시저럴 걷기로 폴백합니다. `Shift`, 긴 클릭 이동, 더블클릭은 1.6배 속도로 재생합니다.
- `👋`, `💖`, 축하 이모트와 아바타 포즈 선택은 액션 시트 포즈를 한 번 재생하고, 이동 입력은 액션을 취소합니다.
- 건물 클릭: 배경 속 길을 따라 입구까지 이동한 뒤 같은 게임 화면 안에서 해당 Scene으로 자동 입장 (`E`를 누르면 즉시 입장)
- `C`: 추적 시점과 전체 보기 전환
- 마우스 휠/모바일 핀치: 광장 추적 시점과 내부 공간 화면 줌 조절. 내부 공간은 이동하는 플레이어를 따라 카메라가 부드럽게 이동합니다.
- 모바일: 화면을 탭해 이동하며, 하단 이모지 아이콘에서 포즈·이모티콘·아바타·앨범·촬영을 선택합니다. 방향 화살표와 걷기·입장 버튼은 표시하지 않습니다.
- 광장 캐릭터 기본 높이는 화면에 표시된 맵 높이의 5.8%이며, 카메라 줌과 함께 확대됩니다.
- 촬영 버튼: 사진 촬영 및 브라우저 앨범 저장
- 분수 광장, 카메라 숍, 카페, 사진관, 마이룸, 커뮤니티 정원을 하나의 게임 월드로 연결
- 광장 NPC는 길 위를 순찰하고, 실내 NPC도 공간 내에서 이동
- 친구 목록, 채팅창, 30개 이모티콘 선택기, 아바타 포즈/이름 꾸미기 제공
- 선택형 액션(촬영·인사·점프)은 반복 재생하지 않습니다. 걷기 시트는 이동 중에만 반복되고, 멈추면 선택 포즈로 돌아갑니다.
- 아바타 설정에서 여자·남자·여우, 포즈, 카메라 브랜드를 선택할 수 있습니다. 선택한 브랜드 로고는 플레이어 머리 위에 표시되며, 연결된 다른 플레이어에게도 공유됩니다.
- 이모트와 인사 버튼을 하나의 이모티콘 선택기로 합쳤으며, 얼굴·손·축하·음식 카테고리에서 30개 이모지를 고를 수 있습니다. 선택한 이모지는 캐릭터 브랜드 로고 위에 표시됩니다.
- 플레이어 아이콘의 목록은 오른쪽 위에 3열×4행으로 표시되고, 12명을 넘으면 스크롤됩니다. 내 캐릭터 아래에는 현재 같은 공간에 있는 플레이어를 3명씩 넘겨 볼 수 있습니다.
- 카메라 브랜드 선택과 머리 위 표시는 `img/brand_logos_svg/`의 SVG 로고를 사용합니다. 아바타 포즈에는 별도의 카메라 이미지를 합성하지 않고 원본 이미지를 그대로 사용합니다. 말풍선 아이콘은 채팅을 열고 닫고, 채팅창은 작은 크기로 최대 5줄을 표시하며 추가 대화를 스크롤할 수 있습니다.
- 오른쪽 아래 원형 미니맵은 월드 배경 이미지를 원형 클리핑 마스크로 표시합니다. `G` 키를 눌러 장소 좌표·이동 영역 디버그 표시를 켜고 끌 수 있습니다.
- WebSocket 서버에 실제 접속한 플레이어만 온라인 목록과 월드에 표시합니다. 광장의 캐릭터는 `NPC`로 구분됩니다. 카메라는 플레이어를 부드럽게 추적하고, 화면 경계에서 맵 밖이 드러나지 않도록 제한합니다.

로그인과 영구 데이터베이스는 포함하지 않습니다. WebSocket 릴레이는 접속 중인 플레이어 위치·공간·채팅을 동기화하며, 사용자 계정·친구 요청 저장은 별도 서비스 연결이 필요합니다.

## 그래픽 진단 결과

### 사용 가능한 이미지

- 메인 월드 배경: `img/cloud_village_plaza.png` (1672×941)
- 테마 월드 배경: `img/camera_club_world_morning.png`, `camera_club_world_sunset.png`, `camera_club_world_night.png`
- 플레이어 아바타 PNG: `img/camera_club_avatar_2d.png`, `camera_club_avatar_wave.png`, `camera_club_avatar_jump.png`, `camera_club_avatar_cheer.png`
- 원본 3×4 모션 시트: `img/camera_club_three_character_walk_cycles.png`, `img/camera_club_three_character_action_motions.png`
- 런타임 투명 시트: `img/cc_walk_sheet.png`, `img/cc_action_sheet.png`
- 좌/우 3×8 걷기 시트: `img/cc_walk8_right.png`, `img/cc_walk8_left.png` (투명 배경, 원본 파일 그대로 사용)
- 분리된 남자·여우 포즈 PNG: `img/camera_club_boy_pose_0.png`–`camera_club_boy_pose_3.png`, `camera_club_fox_pose_0.png`–`camera_club_fox_pose_3.png`
- 카메라 원본 및 모델별 PNG: `img/camera_brands_models_lenses_white.png`, `camera_Canon_EOS_R5_Mark_II.png`, `camera_Nikon_Z8.png`, `camera_Sony_A7R_V.png`, `camera_Fujifilm_X-T5.png`, `camera_Panasonic_LUMIX_S5II.png`, `camera_Leica_Q3.png`
- 카메라 브랜드 로고 SVG: `img/brand_logos_svg/Canon.svg`, `Nikon.svg`, `Sony.svg`, `Fujifilm.svg`, `Panasonic.svg`, `Leica.svg`
- NPC 및 캐릭터 PNG: `img/camera_club_npc_boy.png`, `camera_club_npc_fox.png`, `camera_club_character_boy.png`, `camera_club_character_fox.png`
- NPC 걷기 시트: `img/npc_girl_walk.png`, `img/camera_club_boy_fullbody_poses_strip.png`, `img/camera_club_fox_fullbody_poses_strip.png` (투명 배경, 4 프레임)
- 추가 포즈 원본: `img/camera_club_boy_fullbody_poses.png`, `img/camera_club_fox_fullbody_poses.png`
- 내부 공간 배경 SVG: `img/space_plaza_iso.svg`, `space_camera_store_iso.svg`, `space_coffee_shop_iso.svg`, `space_community_garden_iso.svg`, `space_my_home_iso.svg`, `space_photo_studio_iso.svg`
- 공간 배경 PNG: `img/camera_club_interior_camera_shop.png`, `camera_club_interior_cafe.png`, `camera_club_interior_my_room.png`, `camera_club_interior_photo_studio.png`, `space_community_garden.png`

### 현재 구현 상태

- 메인 광장은 `cloud_village_plaza.png`를 실제 배경 이미지로 캔버스에 로드한다.
- 캐릭터와 NPC는 PNG 이미지로 렌더링하며, NPC는 광장 길과 실내 공간을 자동 순찰한다.
- 아바타 선택은 남자·여우의 분리 포즈 PNG와 여자 포즈 PNG를 사용하며, 선택된 포즈는 온라인 플레이어와 목록에도 반영된다.
- 남자 포즈는 촬영·인사·점프·걷기, 여우 포즈는 촬영·인사·걷기·대기 순서로 실제 PNG 동작과 라벨을 맞춘다.
- 선택한 카메라 브랜드 로고는 SVG로 머리 위 배지에 표시되고 온라인 상태를 통해 다른 플레이어에게도 전달된다. 포즈 이미지에는 카메라를 합성하지 않는다.
- 플레이어·원격 플레이어·광장 및 실내 NPC는 좌/우 8프레임 시트에서 캐릭터별 행을 사용한다. 광장 이동 방향은 등각 좌표를 화면 좌우 기준으로 변환하며, 실내 이동은 좌우/상하 방향 상태를 갱신한다. 걷는 동안 가벼운 상하 바운스를 적용한다. 달리기는 걷기 시트를 1.6배 속도로 재생하고, 촬영·인사·점프 액션은 기존 액션 시트 프레임을 사용한다. 8프레임 시트가 로드되지 않으면 기존 4프레임/프로시저럴 모션으로 폴백한다. 액션 이벤트는 WebSocket으로 전달된다.
- 온라인 목록은 3열×4행으로 표시되며, 같은 공간 플레이어 미니 목록은 3명씩 페이지 이동한다. 공간 채팅은 작은 창으로 하단 중앙에 표시되고 로그는 최대 5줄씩 스크롤할 수 있다.
- 카메라 상점, 카페, 마이룸, 사진관은 새 `camera_club_interior_*.png` 배경을 사용하며 정원은 전용 PNG를 사용한다.
- 월드가 로드되지 않아도 임의의 도형 월드로 대체하지 않는다.
- WASD/화살표, 마우스/터치 클릭 이동, 추적/전체 보기 카메라, 휠/핀치 줌, 타일 충돌, NPC 및 건물 인접 상호작용을 사용한다.

### 모션 시트 재생성

Python 3와 Pillow, NumPy가 필요합니다. 패키지가 없다면 `py -m pip install Pillow numpy`로 설치한 뒤 프로젝트 루트에서 실행하세요.

```powershell
py scripts\prepare_character_sheets.py
```

스크립트는 크림색 배경과 바닥 그림자를 줄이고, 프레임별 투명 영역을 잘라 발 기준선을 맞춘 `img/cc_walk_sheet.png`와 `img/cc_action_sheet.png`를 생성합니다. 웹 실행 시 두 출력 시트를 로드하며 이미지가 준비되기 전에는 선택된 정지 아바타 이미지를 사용합니다.

### 추가로 필요한 개별 배경 에셋

메인 월드의 건물과 나무·가구가 별도 투명 이미지로 분리되어 있지는 않다. 아래 투명 PNG/SVG가 추가되면 건물 겹침과 개별 충돌을 더 정확하게 개선할 수 있다.

- `building_camera_store.png/svg`
- `building_camera_cafe.png/svg`
- `building_my_room.png/svg`
- `building_photo_studio.png/svg`
- `prop_plaza_fountain.png/svg`
- `prop_community_garden.png/svg`
- `prop_tree.png/svg`
- `prop_bench.png/svg`
- `prop_lamp.png/svg`
- `prop_flower_bed.png/svg`







