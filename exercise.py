"""
Day 04 실습: SQL 심화 - JOIN, 서브쿼리, 윈도우 함수

이 파일의 TODO 부분을 완성하세요.
"""
import sqlite3
from typing import List, Tuple


def create_connection() -> sqlite3.Connection:
    """메모리 데이터베이스 연결"""
    return sqlite3.connect(':memory:')


def setup_database(conn: sqlite3.Connection) -> None:
    """테스트용 테이블 및 데이터 생성"""
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            city TEXT
        );

        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price INTEGER
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            order_date TEXT
        );

        CREATE TABLE employees (
            emp_id INTEGER PRIMARY KEY,
            name TEXT,
            department TEXT,
            salary INTEGER,
            hire_date TEXT
        );

        -- 고객
        INSERT INTO customers VALUES
        (1, '김철수', '서울'), (2, '이영희', '부산'),
        (3, '박민수', '서울'), (4, '정수진', '대전'),
        (5, '홍길동', '인천');

        -- 상품
        INSERT INTO products VALUES
        (1, '노트북', '전자기기', 1500000),
        (2, '마우스', '주변기기', 30000),
        (3, '키보드', '주변기기', 80000),
        (4, '모니터', '전자기기', 350000),
        (5, '헤드셋', '주변기기', 120000);

        -- 주문 (고객5 홍길동은 주문 없음)
        INSERT INTO orders VALUES
        (1, 1, 1, 1, '2024-01-15'),
        (2, 1, 2, 2, '2024-01-16'),
        (3, 2, 1, 1, '2024-01-17'),
        (4, 2, 3, 1, '2024-01-18'),
        (5, 3, 4, 2, '2024-01-19'),
        (6, 1, 5, 1, '2024-01-20'),
        (7, 4, 2, 3, '2024-01-21');

        -- 직원
        INSERT INTO employees VALUES
        (1, '김사장', 'CEO', 15000, '2015-01-01'),
        (2, '이부장', '개발팀', 8000, '2018-03-15'),
        (3, '박과장', '개발팀', 6000, '2019-07-01'),
        (4, '정대리', '개발팀', 4500, '2021-02-20'),
        (5, '홍사원', '개발팀', 3500, '2023-05-05'),
        (6, '강부장', '마케팅', 7500, '2017-09-01'),
        (7, '조과장', '마케팅', 5500, '2020-11-15'),
        (8, '윤대리', '마케팅', 4000, '2022-01-01');
    """)
    conn.commit()


# ============================================================
# Part 1: JOIN
# ============================================================

def inner_join_orders_customers(conn: sqlite3.Connection) -> List[Tuple]:
    """INNER JOIN: 주문과 고객 연결

    Returns:
        List[Tuple]: (order_id, customer_name, order_date) 튜플 리스트
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT o.order_id, c.name, o.order_date
        FROM orders o
        INNER JOIN customers c ON o.customer_id = c.customer_id
        ORDER BY o.order_id
    """)
    return cursor.fetchall()


def join_three_tables(conn: sqlite3.Connection) -> List[Tuple]:
    """세 테이블 JOIN: 주문 상세 정보

    Returns:
        List[Tuple]: (order_id, customer_name, product_name, quantity, total_amount)
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            o.order_id,
            c.name AS customer_name,
            p.name AS product_name,
            o.quantity,
            p.price * o.quantity AS total_amount
        FROM orders o
        INNER JOIN customers c ON o.customer_id = c.customer_id
        INNER JOIN products p ON o.product_id = p.product_id
        ORDER BY o.order_id
    """)
    return cursor.fetchall()


def left_join_customers_orders(conn: sqlite3.Connection) -> List[Tuple]:
    """LEFT JOIN: 모든 고객 + 주문 정보

    Returns:
        List[Tuple]: (customer_id, customer_name, order_count)
        주문이 없는 고객은 order_count = 0
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            c.customer_id,
            c.name,
            COUNT(o.order_id) AS order_count
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY c.customer_id, c.name
        ORDER BY c.customer_id
    """)
    return cursor.fetchall()


def find_customers_without_orders(conn: sqlite3.Connection) -> List[Tuple]:
    """주문이 없는 고객 찾기

    Returns:
        List[Tuple]: (customer_id, customer_name)
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.customer_id, c.name
        FROM customers c
        LEFT JOIN orders o ON c.customer_id = o.customer_id
        WHERE o.order_id IS NULL
    """)
    return cursor.fetchall()


# ============================================================
# Part 2: 서브쿼리
# ============================================================

def subquery_above_average_salary(conn: sqlite3.Connection) -> List[Tuple]:
    """평균 급여 이상 직원 조회

    Returns:
        List[Tuple]: (name, department, salary)
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, department, salary
        FROM employees
        WHERE salary >= (SELECT AVG(salary) FROM employees)
        ORDER BY salary DESC
    """)
    return cursor.fetchall()


def subquery_max_salary_per_dept(conn: sqlite3.Connection) -> List[Tuple]:
    """부서별 최고 급여 직원

    Returns:
        List[Tuple]: (name, department, salary)
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, department, salary
        FROM employees
        WHERE (department, salary) IN (
            SELECT department, MAX(salary)
            FROM employees
            GROUP BY department
        )
        ORDER BY salary DESC
    """)
    return cursor.fetchall()


def subquery_salary_with_dept_avg(conn: sqlite3.Connection) -> List[Tuple]:
    """각 직원의 급여와 부서 평균 비교

    Returns:
        List[Tuple]: (name, department, salary, dept_avg)
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            name,
            department,
            salary,
            (
                SELECT ROUND(AVG(salary), 0)
                FROM employees e2
                WHERE e2.department = e1.department
            ) AS dept_avg
        FROM employees e1
        ORDER BY department, salary DESC
    """)
    return cursor.fetchall()


# ============================================================
# Part 3: 윈도우 함수
# ============================================================

def window_salary_rank(conn: sqlite3.Connection) -> List[Tuple]:
    """급여 순위 (전체)

    Returns:
        List[Tuple]: (name, salary, rank)
        RANK() 함수 사용, 내림차순
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            name,
            salary,
            RANK() OVER (ORDER BY salary DESC) AS rank
        FROM employees
        ORDER BY rank
    """)
    return cursor.fetchall()


def window_dept_salary_rank(conn: sqlite3.Connection) -> List[Tuple]:
    """부서별 급여 순위

    Returns:
        List[Tuple]: (name, department, salary, dept_rank)
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            name,
            department,
            salary,
            RANK() OVER (PARTITION BY department ORDER BY salary DESC) AS dept_rank
        FROM employees
        ORDER BY department, dept_rank
    """)
    return cursor.fetchall()


def window_cumulative_sum(conn: sqlite3.Connection) -> List[Tuple]:
    """날짜순 누적 주문 금액

    Returns:
        List[Tuple]: (order_date, amount, cumulative_total)
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            o.order_date,
            p.price * o.quantity AS amount,
            SUM(p.price * o.quantity) OVER (ORDER BY o.order_date) AS cumulative_total
        FROM orders o
        JOIN products p ON o.product_id = p.product_id
        ORDER BY o.order_date
    """)
    return cursor.fetchall()


def window_lag_prev_salary(conn: sqlite3.Connection) -> List[Tuple]:
    """이전 직원과 급여 비교 (급여 순)

    Returns:
        List[Tuple]: (name, salary, prev_salary, diff)
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            name,
            salary,
            LAG(salary, 1) OVER (ORDER BY salary DESC) AS prev_salary,
            salary - COALESCE(LAG(salary, 1) OVER (ORDER BY salary DESC), salary) AS diff
        FROM employees
        ORDER BY salary DESC
    """)
    return cursor.fetchall()


# ============================================================
# Part 4: 고급 SQL
# ============================================================

def case_salary_grade(conn: sqlite3.Connection) -> List[Tuple]:
    """급여 등급 분류

    Returns:
        List[Tuple]: (name, salary, grade)
        grade: 7000이상='A', 5000이상='B', 3000이상='C', 그외='D'
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            name,
            salary,
            CASE
                WHEN salary >= 7000 THEN 'A'
                WHEN salary >= 5000 THEN 'B'
                WHEN salary >= 3000 THEN 'C'
                ELSE 'D'
            END AS grade
        FROM employees
        ORDER BY salary DESC
    """)
    return cursor.fetchall()


def cte_dept_stats(conn: sqlite3.Connection) -> List[Tuple]:
    """CTE로 부서별 통계 계산

    Returns:
        List[Tuple]: (department, emp_count, avg_salary, total_salary)
    """
    cursor = conn.cursor()
    cursor.execute("""
        WITH dept_stats AS (
            SELECT
                department,
                COUNT(*) AS emp_count,
                ROUND(AVG(salary), 0) AS avg_salary,
                SUM(salary) AS total_salary
            FROM employees
            GROUP BY department
        )
        SELECT * FROM dept_stats
        ORDER BY total_salary DESC
    """)
    return cursor.fetchall()


def top_n_per_group(conn: sqlite3.Connection, n: int = 2) -> List[Tuple]:
    """부서별 급여 TOP N

    Args:
        n: 상위 몇 명 (기본값 2)

    Returns:
        List[Tuple]: (name, department, salary, dept_rank)
    """
    cursor = conn.cursor()
    cursor.execute(f"""
        WITH ranked AS (
            SELECT
                name,
                department,
                salary,
                ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC) AS dept_rank
            FROM employees
        )
        SELECT name, department, salary, dept_rank
        FROM ranked
        WHERE dept_rank <= {n}
        ORDER BY department, dept_rank
    """)
    return cursor.fetchall()


# ============================================================
# 테스트 실행
# ============================================================

if __name__ == '__main__':
    conn = create_connection()
    setup_database(conn)

    print("=== INNER JOIN ===")
    result = inner_join_orders_customers(conn)
    if result:
        for row in result[:3]:
            print(row)

    print("\n=== LEFT JOIN 고객별 주문 수 ===")
    result = left_join_customers_orders(conn)
    if result:
        for row in result:
            print(row)

    print("\n=== 평균 이상 급여 ===")
    result = subquery_above_average_salary(conn)
    if result:
        for row in result:
            print(row)

    print("\n=== 급여 순위 ===")
    result = window_salary_rank(conn)
    if result:
        for row in result[:5]:
            print(row)

    conn.close()
