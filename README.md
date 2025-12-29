# Day 04 실습: SQL 심화 - JOIN, 서브쿼리, 윈도우 함수

## 🎯 이 실습을 완료하면?

이 실습을 통해 다음 역량을 갖추게 됩니다:

| 배우는 것 | 실무 활용 |
|----------|----------|
| `INNER JOIN`, `LEFT JOIN` | 여러 테이블 연결 및 데이터 통합 |
| 서브쿼리 (WHERE, SELECT) | 복잡한 조건 필터링 및 계산 |
| 윈도우 함수 (`RANK`, `LAG`, `SUM OVER`) | 순위, 누적합, 이전값 비교 |
| `CASE WHEN`, `CTE` | 조건부 분류 및 쿼리 구조화 |

> 💡 **SQL 심화란?** 기본 SELECT를 넘어, 실무에서 자주 사용하는 복잡한 데이터 분석 쿼리를 작성하는 능력!

---

## 📚 사전 준비

Day01~Day03 실습을 완료했다면 Git과 Docker가 이미 설치되어 있습니다.

```bash
# 확인
git --version
docker --version
```

> ⚠️ **중요**: Docker Desktop이 **실행 중**이어야 합니다!

---

## 🚀 Step by Step 실습 가이드

### Step 1: 저장소 Fork & Clone

```bash
# YOUR_USERNAME을 본인의 GitHub 사용자명으로 변경
git clone https://github.com/YOUR_USERNAME/day04-python-exercise.git
cd day04-python-exercise
```

### Step 2: 현재 상태 확인

```bash
docker compose run --rm test
```

20개 테스트가 모두 **FAILED**로 나오는 것이 정상입니다!

### Step 3: 단계별 구현하기

| 순서 | 함수명 | 테스트 명령어 |
|------|--------|-------------|
| **Part 1: JOIN** | | |
| 1 | `inner_join_orders_customers` | `pytest test_exercise.py::TestInnerJoin -v` |
| 2 | `join_three_tables` | `pytest test_exercise.py::TestJoinThreeTables -v` |
| 3 | `left_join_customers_orders` | `pytest test_exercise.py::TestLeftJoin -v` |
| 4 | `find_customers_without_orders` | `pytest test_exercise.py::TestFindCustomersWithoutOrders -v` |
| **Part 2: 서브쿼리** | | |
| 5 | `subquery_above_average_salary` | `pytest test_exercise.py::TestSubqueryAboveAverage -v` |
| 6 | `subquery_max_salary_per_dept` | `pytest test_exercise.py::TestSubqueryMaxPerDept -v` |
| 7 | `subquery_salary_with_dept_avg` | `pytest test_exercise.py::TestSubquerySalaryWithDeptAvg -v` |
| **Part 3: 윈도우 함수** | | |
| 8 | `window_salary_rank` | `pytest test_exercise.py::TestWindowSalaryRank -v` |
| 9 | `window_dept_salary_rank` | `pytest test_exercise.py::TestWindowDeptSalaryRank -v` |
| 10 | `window_cumulative_sum` | `pytest test_exercise.py::TestWindowCumulativeSum -v` |
| 11 | `window_lag_prev_salary` | `pytest test_exercise.py::TestWindowLag -v` |
| **Part 4: 고급 SQL** | | |
| 12 | `case_salary_grade` | `pytest test_exercise.py::TestCaseSalaryGrade -v` |
| 13 | `cte_dept_stats` | `pytest test_exercise.py::TestCteDeptStats -v` |
| 14 | `top_n_per_group` | `pytest test_exercise.py::TestTopNPerGroup -v` |

> 💡 테스트 명령어 앞에 `docker compose run --rm test` 를 붙여서 실행하세요!

### Step 4: 전체 테스트 통과 확인

```bash
docker compose run --rm test
```

**20 passed**가 나오면 성공!

### Step 5: GitHub에 Push

```bash
git add .
git commit -m "feat: 모든 함수 구현 완료"
git push origin main
```

---

## 💡 막혔을 때는?

각 단계별로 정답이 포함된 브랜치가 준비되어 있습니다:

| 브랜치 | 포함된 함수 |
|--------|-----------|
| `base` | 빈칸 상태 (시작점) |
| `step-1` | Part 1: JOIN (4개) |
| `step-2` | + Part 2: 서브쿼리 (3개) |
| `step-3` | + Part 3: 윈도우 함수 (4개) |
| `step-4` | + Part 4: 고급 SQL (3개) |
| `main` | 모든 함수 완성 |

### 정답 확인 방법

```bash
# step-1에서 추가된 코드 확인
git diff base step-1 -- exercise.py
```

---

## 📝 SQL 문법 힌트

### JOIN
```sql
-- INNER JOIN: 양쪽 테이블에 있는 데이터만
SELECT o.order_id, c.name
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id;

-- LEFT JOIN: 왼쪽 테이블 전체 + 오른쪽 매칭
SELECT c.name, COUNT(o.order_id)
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id;
```

### 서브쿼리
```sql
-- WHERE 절 서브쿼리
SELECT * FROM employees
WHERE salary >= (SELECT AVG(salary) FROM employees);

-- 스칼라 서브쿼리 (SELECT 절)
SELECT name, (SELECT AVG(salary) FROM employees) AS avg_all
FROM employees;
```

### 윈도우 함수
```sql
-- 전체 순위
RANK() OVER (ORDER BY salary DESC)

-- 그룹별 순위
RANK() OVER (PARTITION BY department ORDER BY salary DESC)

-- 누적합
SUM(amount) OVER (ORDER BY date)

-- 이전 행 값
LAG(salary, 1) OVER (ORDER BY salary DESC)
```

### CASE와 CTE
```sql
-- CASE WHEN
CASE
    WHEN salary >= 7000 THEN 'A'
    WHEN salary >= 5000 THEN 'B'
    ELSE 'C'
END AS grade

-- CTE (Common Table Expression)
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (...) AS rn
    FROM employees
)
SELECT * FROM ranked WHERE rn <= 2;
```

---

## 🐳 Docker 명령어 모음

| 명령어 | 설명 |
|--------|------|
| `docker compose run --rm test` | 전체 테스트 실행 |
| `docker compose run --rm test pytest test_exercise.py::TestXXX -v` | 특정 테스트만 실행 |
| `docker compose run --rm shell` | Python 대화형 셸 (디버깅용) |

---

## ⚠️ 자주 발생하는 오류

### "sqlite3.OperationalError: near ..."

**원인**: SQL 문법 오류

**해결**: 쿼리 문법 확인 (쉼표, 괄호 등)

### "cannot unpack non-iterable NoneType"

**원인**: 함수에서 `return`이 없음

**해결**: `cursor.fetchall()` 결과를 반환하는지 확인

### 서브쿼리 결과가 비어있음

**원인**: 조건이 너무 엄격하거나 잘못됨

**해결**: 서브쿼리만 따로 실행해서 결과 확인

---

## 📁 파일 구조

```
day04-python-exercise/
├── README.md              # 이 파일 (실습 가이드)
├── exercise.py            # 🎯 빈칸 채우기 대상
├── test_exercise.py       # 테스트 코드 (수정 금지)
├── requirements.txt       # Python 패키지 목록
├── Dockerfile             # Docker 이미지 설정
├── docker-compose.yml     # Docker 서비스 설정
└── .github/workflows/test.yml
```

---

## 🎉 실습 완료 체크리스트

- [ ] 모든 20개 테스트 통과
- [ ] GitHub에 Push 완료
- [ ] GitHub Actions에서 ✅ 확인

**Day 04 완료! Python-SQL 연동 파이프라인을 배웁니다.** 🚀
