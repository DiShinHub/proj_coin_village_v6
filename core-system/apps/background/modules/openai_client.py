from background.modules.log import system_module_log
from background.config.config import Config

import inspect

class OpenAiClient():

    def __init__(self):
        self.log = system_module_log
        self.client, self.model = Config().set_openai()

    def ask(self, prompt, system=None, max_tokens=800):

        try:
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content

        except Exception as e:
            self.log.info(f"class : {self.__class__.__name__}, method : {inspect.currentframe().f_code.co_name}, error : {str(e)}")
            raise
