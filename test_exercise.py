"""
Day 04 실습 테스트
"""
import pytest
from exercise import (
    create_connection,
    setup_database,
    inner_join_orders_customers,
    join_three_tables,
    left_join_customers_orders,
    find_customers_without_orders,
    subquery_above_average_salary,
    subquery_max_salary_per_dept,
    subquery_salary_with_dept_avg,
    window_salary_rank,
    window_dept_salary_rank,
    window_cumulative_sum,
    window_lag_prev_salary,
    case_salary_grade,
    cte_dept_stats,
    top_n_per_group,
)


@pytest.fixture
def db():
    """테스트용 DB"""
    conn = create_connection()
    setup_database(conn)
    yield conn
    conn.close()


# ============================================================
# Part 1: JOIN 테스트
# ============================================================

class TestInnerJoin:
    def test_returns_correct_count(self, db):
        """INNER JOIN 결과 개수"""
        result = inner_join_orders_customers(db)
        assert result is not None
        assert len(result) == 7  # 7개 주문

    def test_returns_correct_columns(self, db):
        """결과 컬럼 확인"""
        result = inner_join_orders_customers(db)
        # (order_id, customer_name, order_date)
        assert len(result[0]) == 3


class TestJoinThreeTables:
    def test_returns_data(self, db):
        """세 테이블 JOIN 결과"""
        result = join_three_tables(db)
        assert result is not None
        assert len(result) == 7

    def test_total_amount_calculation(self, db):
        """total_amount 계산 확인"""
        result = join_three_tables(db)
        # (order_id, customer_name, product_name, quantity, total_amount)
        # 첫 주문: 노트북 1개 = 1500000
        first_order = [r for r in result if r[0] == 1][0]
        assert first_order[4] == 1500000


class TestLeftJoin:
    def test_includes_all_customers(self, db):
        """모든 고객 포함 확인"""
        result = left_join_customers_orders(db)
        assert len(result) == 5  # 5명의 고객

    def test_correct_order_count(self, db):
        """주문 수 정확성"""
        result = left_join_customers_orders(db)
        result_dict = {r[1]: r[2] for r in result}
        # 김철수: 3건, 홍길동: 0건
        assert result_dict['김철수'] == 3
        assert result_dict['홍길동'] == 0


class TestFindCustomersWithoutOrders:
    def test_finds_correct_customer(self, db):
        """주문 없는 고객 찾기"""
        result = find_customers_without_orders(db)
        assert len(result) == 1
        assert result[0][1] == '홍길동'


# ============================================================
# Part 2: 서브쿼리 테스트
# ============================================================

class TestSubqueryAboveAverage:
    def test_filters_correctly(self, db):
        """평균 이상 필터링"""
        result = subquery_above_average_salary(db)
        assert result is not None
        # 평균 급여 계산: (15000+8000+6000+4500+3500+7500+5500+4000)/8 = 6750
        # 6750 이상: 김사장(15000), 이부장(8000), 강부장(7500)
        assert len(result) == 3


class TestSubqueryMaxPerDept:
    def test_finds_max_per_dept(self, db):
        """부서별 최고 급여자"""
        result = subquery_max_salary_per_dept(db)
        dept_max = {r[1]: r[2] for r in result}
        # CEO: 15000, 개발팀: 8000, 마케팅: 7500
        assert dept_max['개발팀'] == 8000
        assert dept_max['마케팅'] == 7500


class TestSubquerySalaryWithDeptAvg:
    def test_includes_dept_avg(self, db):
        """부서 평균 포함 확인"""
        result = subquery_salary_with_dept_avg(db)
        # (name, department, salary, dept_avg)
        assert len(result[0]) == 4


# ============================================================
# Part 3: 윈도우 함수 테스트
# ============================================================

class TestWindowSalaryRank:
    def test_correct_ranking(self, db):
        """전체 급여 순위"""
        result = window_salary_rank(db)
        # 최고 급여가 1위
        assert result[0][2] == 1  # rank
        assert result[0][1] == 15000  # 김사장 급여


class TestWindowDeptSalaryRank:
    def test_dept_ranking(self, db):
        """부서별 급여 순위"""
        result = window_dept_salary_rank(db)
        # 각 부서의 1위 확인
        dept_leaders = [r for r in result if r[3] == 1]
        assert len(dept_leaders) == 3  # 3개 부서


class TestWindowCumulativeSum:
    def test_cumulative_calculation(self, db):
        """누적 합계 계산"""
        result = window_cumulative_sum(db)
        # 첫 번째 = 단일 금액, 마지막 = 전체 합계
        assert result[0][2] == result[0][1]  # 첫 번째
        assert result[-1][2] >= result[-2][2]  # 마지막이 더 큼


class TestWindowLag:
    def test_lag_calculation(self, db):
        """LAG 계산"""
        result = window_lag_prev_salary(db)
        # 첫 번째는 이전 값 없음 (NULL)
        # (name, salary, prev_salary, diff)
        assert len(result[0]) == 4


# ============================================================
# Part 4: 고급 SQL 테스트
# ============================================================

class TestCaseSalaryGrade:
    def test_grade_assignment(self, db):
        """급여 등급 분류"""
        result = case_salary_grade(db)
        result_dict = {r[0]: r[2] for r in result}
        # 김사장 15000 -> A, 홍사원 3500 -> C
        assert result_dict['김사장'] == 'A'
        assert result_dict['홍사원'] == 'C'


class TestCteDeptStats:
    def test_dept_stats(self, db):
        """CTE 부서별 통계"""
        result = cte_dept_stats(db)
        # (department, emp_count, avg_salary, total_salary)
        result_dict = {r[0]: r for r in result}
        # 개발팀: 4명
        assert result_dict['개발팀'][1] == 4


class TestTopNPerGroup:
    def test_top_2_per_dept(self, db):
        """부서별 TOP 2"""
        result = top_n_per_group(db, 2)
        # 각 부서에서 2명씩 (CEO 제외하면 개발4, 마케팅3 중 2명씩)
        dept_counts = {}
        for r in result:
            dept = r[1]
            dept_counts[dept] = dept_counts.get(dept, 0) + 1

        for dept, count in dept_counts.items():
            assert count <= 2


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
