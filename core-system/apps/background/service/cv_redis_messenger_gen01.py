from background.middlewares.service_handler import ServiceHandler

from background.modules.log import Log
from background.modules.slack import Slack
from background.modules.redis import r as redis_single

import time
import os

class CVRedisMessengerGen01(ServiceHandler):
    """
    Service Name : Redis 메시지 전송기
    Generation : 01

    Desc :
    - 각 서비스가 Redis slack_msg_box에 쌓은 알림을 꺼내 하나의 메시지로 합쳐 Slack(#coinvillage)에 전송한다.
    """
    pref_slack_msg_box = "slack_msg_box"

    def __init__(
            self, 
            seq=None, 
            service_options=None,
            interval_options=None,
            schedule_options=None
        ):
        super().__init__(seq, interval_options, schedule_options)

        self.log = Log(os.path.basename(__file__)).get_logger()
        self.seq = seq
        self.service_options = service_options
        
        self.redis = redis_single
        self.slack = Slack(channel="#coinvillage")
    
    def main(self):

        try:
            data_list = self.get_msg_from_queue()
            if data_list:
                self.post_msg_from_queue(data_list)

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, error : {str(e)}")
                    
    def get_msg_from_queue(self):
        
        data_list = self.redis.lrange_all(self.pref_slack_msg_box)
        return data_list
                
    def post_msg_from_queue(self, data_list):

        msg = ""
        for item in reversed(data_list):
            self.redis.lpop(self.pref_slack_msg_box)
            item = item.decode("utf-8")

            if msg:
                msg += f"\n{item}"
            
            else:
                msg = f"{item}" 

        if msg:
            self.slack.post_msg(msg)
