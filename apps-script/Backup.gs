/**
 * 시트 주간 자동 백업 (팀 시트마다 한 번씩 설치)
 *
 * 하는 일: 매주 월요일 새벽 4~5시에 이 구글 시트 전체를 복사해서
 *          내 드라이브 "야구팀 시트 백업/<시트 이름>" 폴더에 "<시트 이름> 2026-12-07" 같은 이름으로 저장해요.
 *          가장 최근 KEEP_WEEKS개만 남기고 오래된 사본은 휴지통으로 보내요(휴지통에서 30일간 복구 가능).
 *
 * 설치 (팀 시트마다, 처음 한 번만):
 *   1. 구글 시트 → 확장 프로그램 → Apps Script
 *   2. 왼쪽 "파일" 옆 + → 스크립트 → 이름 "Backup" → 이 파일 내용 전체 붙여넣기 → 저장
 *   3. 위쪽 함수 선택에서 setupWeeklyBackup 선택 → ▶ 실행 → 권한 허용 (드라이브 접근 권한을 새로 물어봐요)
 *   4. 바로 한 번 백업해 보려면 backupNow 선택 → ▶ 실행 → 드라이브에서 폴더 확인
 *
 * 참석·라인업 웹앱 배포는 다시 할 필요 없어요(웹앱은 이 파일을 쓰지 않아요).
 * 끄려면 removeWeeklyBackup 을 실행하세요.
 *
 * 복구: 드라이브 백업 폴더에서 원하는 날짜 사본을 열고, 필요한 탭을
 *       탭 이름 우클릭 → "다른 스프레드시트로 복사"로 원래 시트에 옮긴 뒤 이름을 맞춰요.
 */
const BACKUP_ROOT = '야구팀 시트 백업';
const KEEP_WEEKS = 12;

function setupWeeklyBackup() {
  removeWeeklyBackup();
  ScriptApp.newTrigger('backupNow').timeBased().onWeekDay(ScriptApp.WeekDay.MONDAY).atHour(4).create();
  return '매주 월요일 새벽 백업을 켰어요';
}

function removeWeeklyBackup() {
  ScriptApp.getProjectTriggers()
    .filter(function (t) { return t.getHandlerFunction() === 'backupNow'; })
    .forEach(function (t) { ScriptApp.deleteTrigger(t); });
}

function backupNow() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const name = ss.getName();
  const folder = backupFolder_(name);
  const stamp = Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd');
  const copy = DriveApp.getFileById(ss.getId()).makeCopy(name + ' ' + stamp, folder);

  // 오래된 사본 정리 (이름 끝의 날짜 기준 최신 KEEP_WEEKS개만 남김)
  const files = [];
  const it = folder.getFiles();
  while (it.hasNext()) files.push(it.next());
  files.sort(function (a, b) { return b.getDateCreated() - a.getDateCreated(); });
  files.slice(KEEP_WEEKS).forEach(function (f) { f.setTrashed(true); });
  return '백업 완료: ' + copy.getName();
}

function backupFolder_(name) {
  const root = folderIn_(DriveApp.getRootFolder(), BACKUP_ROOT);
  return folderIn_(root, name);
}

function folderIn_(parent, name) {
  const it = parent.getFoldersByName(name);
  return it.hasNext() ? it.next() : parent.createFolder(name);
}
