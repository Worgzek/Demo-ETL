from airflow import DAG
from airflow.operators.empty import EmptyOperator
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta
default_args = {
    'owner': 'mindx_de',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
}
with DAG(
    dag_id='buoi11_dvdrental_revenue_report',
    default_args=default_args,
    description='Pipeline tự động tính toán doanh thu phim hàng ngày',
    schedule_interval='@daily', # Lịch chạy: Chạy mỗi ngày 1 lần lúc 00:00 [cite: 161]
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['dvdrental', 'reporting', 'buoi11'],
) as dag:
    # Khai báo các Task (Các nút trên Graph) [cite: 186-188]
    task_start = EmptyOperator(
        task_id='start_pipeline'
    )
    # Sử dụng BashOperator để gọi script Python bên ngoài 
    # Đường dẫn /opt/airflow/... là đường dẫn tuyệt đối BÊN TRONG container Docker
    task_run_etl = BashOperator(
        task_id='run_etl_revenue_script',
        bash_command='python /opt/airflow/dags/scripts/buoi11.py',
    )
    task_end = EmptyOperator(
        task_id='end_pipeline'
    )
    # Thiết lập Dependency (Thứ tự chạy) [cite: 153-156]
    # start -> run_etl -> end
    task_start >> task_run_etl >> task_end