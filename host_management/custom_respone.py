from rest_framework.response import Response


class Success(Response):
    def __init__(self, data=""):
        data = {
            'result': True,
            'message': 'success',
            'data': data
        }
        super().__init__(data)


class Fail(Response):
    def __init__(self, message=""):
        data = {
            'result': False,
            'message': message,
            'data': ''
        }
        super().__init__(data)
