import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
from urllib.parse import quote, unquote, urlparse
import uuid
import time
from datetime import datetime
import subprocess
import boto3
try:
    # 优先从 .env 加载环境变量（若安装了 python-dotenv）
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    # 若未安装 dotenv 或加载失败，则忽略，boto3 仍可直接读取系统环境变量
    pass


class PostProcess:
    """
    A example node

    Class methods
    -------------
    INPUT_TYPES (dict):
        Tell the main program input parameters of nodes.
    IS_CHANGED:
        optional method to control when the node is re executed.

    Attributes
    ----------
    RETURN_TYPES (`tuple`):
        The type of each element in the output tuple.
    RETURN_NAMES (`tuple`):
        Optional: The name of each output in the output tuple.
    FUNCTION (`str`):
        The name of the entry-point method. For example, if `FUNCTION = "execute"` then it will run Example().execute()
    OUTPUT_NODE ([`bool`]):
        If this node is an output node that outputs a result/image from the graph. The SaveImage node is an example.
        The backend iterates on these output nodes and tries to execute all their parents if their parent graph is properly connected.
        Assumed to be False if not present.
    CATEGORY (`str`):
        The category the node should appear in the UI.
    DEPRECATED (`bool`):
        Indicates whether the node is deprecated. Deprecated nodes are hidden by default in the UI, but remain
        functional in existing workflows that use them.
    EXPERIMENTAL (`bool`):
        Indicates whether the node is experimental. Experimental nodes are marked as such in the UI and may be subject to
        significant changes or removal in future versions. Use with caution in production workflows.
    execute(s) -> tuple || None:
        The entry point method. The name of this method must be the same as the value of property `FUNCTION`.
        For example, if `FUNCTION = "execute"` then this method's name must be `execute`, if `FUNCTION = "foo"` then it must be `foo`.
    """
    def __init__(self):
       
        # 从环境变量中读取凭证与区域；若未设置，boto3 也会按其默认的凭证链解析
        self.s3 = boto3.client(
            's3',
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
            region_name=os.getenv('AWS_REGION')
        )

    @classmethod
    def INPUT_TYPES(s):
        """
            Return a dictionary which contains config for all input fields.
            Some types (string): "MODEL", "VAE", "CLIP", "CONDITIONING", "LATENT", "IMAGE", "INT", "STRING", "FLOAT".
            Input types "INT", "STRING" or "FLOAT" are special values for fields on the node.
            The type can be a list for selection.

            Returns: `dict`:
                - Key input_fields_group (`string`): Can be either required, hidden or optional. A node class must have property `required`
                - Value input_fields (`dict`): Contains input fields config:
                    * Key field_name (`string`): Name of a entry-point method's argument
                    * Value field_config (`tuple`):
                        + First value is a string indicate the type of field or a list for selection.
                        + Second value is a config for type "INT", "STRING" or "FLOAT".
        """
        return {
            "required": {
                "image": ("IMAGE",),
            },
        }

    RETURN_TYPES = ("STRING", )
    OUTPUT_IS_LIST = (False, )
    RETURN_NAMES   = ("urls", )
    FUNCTION = "test"
    # OUTPUT_NODE = True
    CATEGORY = "Add Template and Text"

    def test(self, image):
        try:
            image = image.detach().cpu().numpy() * 255.0 + 0.5
            print(image.shape)

            client_id = str(uuid.uuid4())
            # timestamp = time.strftime("%Y%m%d_%H%M%S")
            now = datetime.now()
            timestamp = now.strftime('%Y%m%d_%H%M%S%f')[:-3]
            date_str = timestamp.split('_')[0]

            image_name = f'{timestamp}_{client_id}.png'

            image = Image.fromarray(image[0].astype(np.uint8))
            image = image.convert('RGB')
            image.save(f'output/{image_name}')

            factor = 360/image.size[1]
            image = image.resize((int(image.size[0]*factor),360), Image.Resampling.LANCZOS)
            image_name_2 = f'{timestamp}_{client_id}_360.png'
            image.save(f'output/{image_name_2}')
            
            urls = []

            # p = subprocess.Popen(['coscmd', 'upload', f'output/{image_name}', "clip_retrieval/tim_files/"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            # out, err = p.communicate()
            self.s3.upload_file(f'output/{image_name}', 'gpcshowtime2', f'ai_image/{date_str}/{image_name}')
            url = "https://cdn2.pubgameshowtime.com/" + quote(f'ai_image/{date_str}/{image_name}')
            print(url)
            urls.append(url)
            self.s3.upload_file(f'output/{image_name_2}', 'gpcshowtime2', f'ai_image/{date_str}/{image_name_2}')

            # urls.append(img_list)
            # print(urls)
            # ui = {"ui": {"text": "\n".join(urls)}}
            urls = ",,".join(urls)

            return (urls,)
        except Exception as e:
            print(e)
            raise ValueError(f"uploading generated images to s3 failed.")

    """
        The node will always be re executed if any of the inputs change but
        this method can be used to force the node to execute again even when the inputs don't change.
        You can make this node return a number or a string. This value will be compared to the one returned the last time the node was
        executed, if it is different the node will be executed again.
        This method is used in the core repo for the LoadImage node where they return the image hash as a string, if the image hash
        changes between executions the LoadImage node is executed again.
    """


# Add custom API routes, using router
from aiohttp import web
from server import PromptServer

@PromptServer.instance.routes.get("/hello")
async def get_hello(request):
    return web.json_response("hello")


# A dictionary that contains all nodes you want to export with their names
# NOTE: names should be globally unique
NODE_CLASS_MAPPINGS = {
    "Template_Text": PostProcess
}

# A dictionary that contains the friendly/humanly readable titles for the nodes
NODE_DISPLAY_NAME_MAPPINGS = {
    "Template_Text": "Add_Template_Text"
}



