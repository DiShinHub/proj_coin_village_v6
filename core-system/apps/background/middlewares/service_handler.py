from background.modules.log import system_module_log
from background.dao.runnable_services_dao import runnableServicesDao

from apscheduler.schedulers.blocking import BlockingScheduler
import time

class ServiceHandler():
    
    def __init__(
            self, 
            seq=None, 
            interval_options=None, 
            schedule_options=None, 
            **kwargs
        ):
        self.log = system_module_log
        self.runnable_service_dao = runnableServicesDao()

        self.seq = seq
        self.interval_options = interval_options
        self.schedule_options = schedule_options

        self.interval_term = None
        if interval_options:
            if interval_options.get("interval_term"):
                self.interval_term = interval_options.get("interval_term")

        # schedule_options 형식 (DB jsonb)
        #   단일 : {"start_hour": 8, "start_min": 30}
        #   복수 : [{"start_hour": 8, "start_min": 30}, {"start_hour": 21, "start_min": 30}]
        # 어느 형식이든 리스트(self.schedule_list)로 맞춰 schedule()에서 사용한다
        self.schedule_list = []
        if isinstance(schedule_options, list):
            self.schedule_list = schedule_options
        elif schedule_options:
            self.schedule_list.append(schedule_options)

    def run(self):
        
        # 실행
        res = self.main()
            
        # 스스로를 종료
        self.runnable_service_dao.update_runnable_services(
            params={
                "activate_yn" : "N"
            },
            seq=self.seq
        )
        return res
    
    def socket(self):
        res = self.main()
        return res

    def schedule(self):
        scheduler = BlockingScheduler()

        # 시간 1개당 cron job 1개를 등록한다. (KST : 컨테이너 TZ 기준)
        job_count = 0
        for schedule in self.schedule_list:
            start_day = schedule.get("start_day")
            start_hour = schedule.get("start_hour")
            start_min = schedule.get("start_min")

            # 값이 모두 없으면 매분 실행이 되므로 등록하지 않는다
            if start_day is None and start_hour is None and start_min is None:
                self.log.info(f"seq : {self.seq}, 시간 정보가 없는 스케줄은 건너뜁니다. : {schedule}")
                continue

            # 시(hour)만 지정하면 그 시간대에 매분 실행되므로 정각으로 맞춘다 (0은 유효한 값)
            if start_hour is not None and start_min is None:
                start_min = 0

            scheduler.add_job(
                self.main,
                'cron',
                day=start_day,
                hour=start_hour,
                minute=start_min,
                second=0,
                max_instances=1,
                coalesce=True
            )
            job_count += 1

        if job_count == 0:
            self.log.info(f"seq : {self.seq}, 등록할 스케줄이 없습니다.")

        scheduler.start()
    
    def interval(self):

        while True:
            self.main()
            if self.interval_term:
                time.sleep(self.interval_term)
    
    def main(self):
        # override here 
        pass