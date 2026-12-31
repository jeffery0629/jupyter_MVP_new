"""PromptLab 第 17、31、32 頁。只讀比較本檔旁邊的 movie，完全不執行該專案。"""
import argparse
import hashlib
import os
import shutil
import subprocess
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "movie"
NOTEBOOK = "notebooks/05_接成服務.ipynb"
TARGETS = {27: "styles.css", 33: "actions.js", 35: "render.js"}
DESCRIPTIONS = {26, 32, 34}
# 這批指紋來自本梯次打包前的 movie。JSON 排版、source 拆行和換行格式不影響比較。
EXPECTED = {'.env.example': '163a0ee70dd7333f79b11a95b80a6dce985ca1f47fe56a624d1e274742f52e09',
 '.gitignore': '940005c82c771a700a4db3080f16fb4a51c85a90e9a7817e45b490d58ad77e40',
 'AGENTS.md': '70c6baf9b89316541e0a24c08950978b9f1fb1a86e2bca81b8a1b321b978ef73',
 'README.md': '1739559aeba7c2606bc6be4c9ab6609dd93112921255155636c5fe49407bfebd',
 'build_modules.py': 'b1474f7111037d320d1838eef0bbdcfcddf1cf32dd98b386226391c558976585',
 'docs/maintainer-guide.md': 'a624d8f304c1d346bdd88a99ad6b0f1a92159c658f77a5de0b3c0943c5325306',
 'docs/student-guide.md': '0526d5df1601c4729349f207faf78510914393bc8f3b7747fd801e2091d68513',
 'movieapp/__init__.py': '6da2c32edac1966a5102caa1a829bfefadc8477d28ceaf5411e6065a57463fed',
 'movieapp/config.py': 'cabd4298d26916c91199863600e2b2a2bcdcc75d62aeacc187a1db5368b77191',
 'movieapp/demo.py': 'f9f1f43305089928200c6dfa705020872afaec20bb9ba3f046f06d332dadf566',
 'movieapp/gemini.py': 'cd9a6e05bedbb186416148e892d9bba34dfffdae10de54ba31985a7acb1b326c',
 'movieapp/http.py': 'b9a63ce02cf65af1ae80c07efd0fe940764d8cece6970771f0e7aa8bfbe7562b',
 'movieapp/merge.py': 'b327075e194d205e88247b8d46d7b25841f3416b6bec3fa725edbdedcea3823c',
 'movieapp/service.py': '5d3e3e570d8baa587fa8babfaef7124f4bec733a119e501b4f489020b733498a',
 'movieapp/sources.py': '8a3b8364e5a014322ca5c7b36c283c98ff5f48afc0c0af81225b38f35d06ff39',
 'movieapp/tmdb.py': '69f5c2a10199a1549ad860fd99aac54f5e87e998a1825ca004121ad2dec2706a',
 'notebooks/00_環境設定.ipynb': 'bcee1895505499a31ee0c2c4bc2dd307be96e747775c425a79e0d41785264a7d',
 'notebooks/01_影城API.ipynb': 'd5ff004ecae2fc4317d0634ebd62817d7d037d3ef5fc394c3c03329fbeab7b8a',
 'notebooks/02_TMDB.ipynb': 'd74c735ba4b0535c87aeb47b051c36f91cbdb199804f57804589671077606c35',
 'notebooks/03_資料整合.ipynb': 'b2ed6e50797fcf5c9468099a612828ed2c8f24d3f66755a830f33d84b064d6e0',
 'notebooks/04_Gemini對話.ipynb': 'c8afb3f72eb41d5cde91c60560be3c9672d870e4b09e851c2844195c0168d92e',
 'requirements-classroom.txt': '87bb1b2438ac798936286ad42276e0973478061210f55379166ee03f99794c58',
 'requirements-dev.txt': 'b8b1698852fbc40095c3b64d310ca8bea1238434ea60871087f621e244df635d',
 'requirements.txt': 'ad0539a79768a3e9f811ad3c40790e1c1d73a68f602c443aa257878768394b40',
 'server/cinema/__init__.py': '9a697dfed04b62db29d89dc3821da5130d0d32ef4fab9b2c8fd7b0f28dc5a183',
 'server/cinema/apps.py': 'ee894d23409d68bfb2c23de259293fdd8d07f2b3d49e506a29a2d3fcbbea7366',
 'server/cinema/payloads.py': '36514f66bcbd00eaf0401ef2e0fbf772fbdf473c79ea77dccf9d315a93c9ff7f',
 'server/cinema/urls.py': 'e61947e1b51edbfe47d5a16ff5b26bdb909c5ad5c8b19522c30ae7d5cdbc7806',
 'server/cinema/views.py': '4eaa25c576fbe4a8c16bac6c562374a7d0ec3e08d0388b8e9ea9db0c39c4b5e8',
 'server/config/__init__.py': '9a2d2d4e84791d684f410f004b8f9331165acec7a0084b24d5eaa06b23161467',
 'server/config/settings.py': 'c2e81f2b3dc90ec33822c1a3929b62fdafff996e834ab4beb993c44ee32f58dd',
 'server/config/urls.py': '2b3f5c95699560f6e20cc7371d19211ec7ea231010be28aa21af8e51013a4a84',
 'server/config/wsgi.py': 'abda53943c65880740917cda78a206801483e65a0d4cd5cd3378d4e5d08ff118',
 'server/manage.py': '05c1e1e51d8317b962c4800a4f6a443a6c3ac00bfbeb67cc72ed884fad3e728d',
 'server/static/actions.js': '7abed679ffbd96399e85651d0ee1da72c0275bd26dcb08a9248bc156f1c52a2a',
 'server/static/app.js': 'b103e5cb3b7710199f77e5ea8223ed1bdb76b4ee1f4dd9cdc3de5548237bbe22',
 'server/static/data.js': 'a94a2f01cd226b64457b89eb557fe59e4deca5e39ae89ea26546fb7b2adf4749',
 'server/static/index.html': 'e5e3be7480f1106befa1cf269e81f6e6445904b84a054a8f35477c4ea01afb58',
 'server/static/keys.js': '2ee75b1e8506cc4d3169f218b779a2c403369c1a36701c6e1738e63897753d30',
 'server/static/render.js': '00b9bfb43a79baa73ecc4ade2e04f997f60726ffc0885a4933c45ad416d1e8f8',
 'server/static/state.js': '6d8192d5a9ebc92acf58d8c058be517140998fcada32aa1feba16568da42d997',
 'server/static/styles.css': 'c361020b1f1b7d9e11da3f118d7f749397b3ca9831dc8837e61ec9b882e3fbe6',
 'tests/frontend_loading.cjs': '5d0dea29979c768f5ba9dbe2ff30338ab7060d0fbe19433e9e75eb15f6227ff1',
 'tests/test_classroom.py': '4c409e0856f5b4fa175cde1dc883b9178219dec5c985e146f112c02074ed88d1',
 'tests/test_release.py': '79917ae4e9c19aeac549a249964b6ae252cd4ef337f10340b58f8d8779630d76',
 'tests/test_service.py': '19839d36a9d44751da7157e97cbe7377c1fa712e10a0f37ad5b6f3e63257adb3',
 'tools/verify_notebooks.py': '67204fa8ab98111b90021533fe4c222286c02936e730c4cec8b896a5fc2f961d'}
CELL_SHA = [('d08a835a7e6d58e4eabed64b23c570814e4aeddd93e667836996a926d4df8a3b',
  'ed5b2151ab73cb434059c785d66d4ced6667d12a15a599b122297935436da4d6'),
 ('d5fb086e9ca85016f63f88be9ebf475fc04a53cd31daa8b0d2f27aea6356d357',
  '78bd7df8600bc5f2ac95d18578b2adb1a5ce0d6f4320f9d0107bd46bc3d18071'),
 ('3c67628e045c04a7d3ca546748b5cb1d0090f45590e30c8f0cf30117fbff2ca1',
  '654ffb448815f7b0a573fc316df1f3ead7329f13a99d334ec039bd2e29db2f7c'),
 ('481781d1deb63faada247fabb258cd906b6037c3b493c43b5d3db5184523b6f2',
  '5e239702e87f868e7f9fce3c5f811247e002229dbc981ccd277dd17f4a60d8bd'),
 ('9937ab0fadd54b1433257071c6afeb94e7b6b4233d2e1e4881d326bc720f5ad2',
  '35e8c2e107722c23fc389bb2765bd371d5f3147ff592e01ee28550a4ed8c5a74'),
 ('fb6c93b4fac0ab316d31e8a8318311b82178bb631625f3bdc8b20f9ddd286062',
  '9278efcb3bd2fde3b17036d9db8dcb0a386cbf6a1683240b3dbc52dcf9c2d1e7'),
 ('9eb092c05798b29135a87680db8337cc2f5086fda6684c0553731c8bf6406c7b',
  '9d2220c82ef57859fa107f5f01ceb1ef62ffc741cd6fdb71dafd177675585ae2'),
 ('2e18014272c6ddc632ddfb7466d4823634b8b619de284bf384882b1fb3ffffa1',
  '9247147bbda82b753fe946679e64e5889241dd88669e04f48f8fde70eed98b2d'),
 ('8eba2562f1dc8baffeee1e9685b5f385119f5086ad3c83d5e88b715057d81bd0',
  '5de7e160f2b5b79c763ba282a967d84780a370a39638f265a0728c3ea4ab215e'),
 ('47625b9af023acd73712b621c20deaae0ff10963cf080ac4185dc386ea1c2bf8',
  'eff1c7425d05e83f9b552b055fb43c1f5dcbcca30f4846e85e1b7b090d87f2c9'),
 ('a71c5dbf142ec64ebfb554508e737946abcaa44035ccc707aed2b95ba1e2afcc',
  'bde58f1a76445ee4bd27281e31d96364c49b1a89079151cb849624bd818f1741'),
 ('305535198b7416edc22139be6c5232f0552aeff74f7135fab06ba1abe3b5ad0c',
  '6260044e10ed22b769403d4f7f341d9b88df46df56d98e2f8ff18430c7e73c78'),
 ('74ddd86bce0b4acd7df754fb8ea1c831521ca136259185b89a0a8c98e0b0b1a7',
  'e7ab8745d54d35a6677fb4a271e8d8020658d2cf118ed6fe4fd13ea1208d9c36'),
 ('08601cc334bc932c8c5b33519456cdb0f83d1420acc04e3a0152ed99b696299d',
  '0a534e8d902e358695ccea2a23dc5cfa5def6a6c766f138633ca031fc75bf49f'),
 ('39edac073a56f2ca3d898ef483c3fb826ba5301ac7422a02f7dae9ecfcc25b95',
  'c81c261738f5d6e6a834a1876ddfe3314fc10742a6fc78bbbb44c33e0ccb8fff'),
 ('46546aa399ad7ec3b6e0c50339f10e07a2b19646cf329f603940f712b8a42fbc',
  'c77d9193f6598a571e273d789b5a930cbd85c880cc9e4d79c6b3ddaec92f0bcd'),
 ('1be082dd473856d7973b854ae8a46d937f995f6c61699db708c6f6f9c2fe0ea0',
  '5e14207271afeef46b7bd8e1453791de10e4e9b2cc4ed3addc8397c8cde3e97f'),
 ('07c3c13757f85cb26767cc47db232b033ff3a68a9c2e50ec649b1ed119ebf1ff',
  '2e3010076f6d4f07c2dd3ffee4383d181545a2f6e9dbeba401341b882d423ede'),
 ('b5a03b28d9308f8a62cb1cc8c17d5b433571853836ddfe5ab3626c73cc6c462c',
  '32aa4a004d85e8a14e63cd026905920b9a71ee097a8fa5d35cf8367f03e114bb'),
 ('9f7edf0d34f9a5cbcceb5e626722facbce8365e528a1a93ff1bde421fc4d187e',
  '7e86d0dd9c055aeb8a3145500350829949994a393be748b428d21a680df3cec8'),
 ('89c18c8382d5ce5cbc7069fa17cf17a1ba7739f911c4126854f07ad1c2072be1',
  '9dd4496652dc196cea39779cd3967bd56bbcfdc6f758c4f7b767341267242db5'),
 ('b15d6872eca471f916f5db58c6eca250fae0411c300327c24bba4e42b32dbbdd',
  '402f40ff890366b6f64f152e4547dbbb6be7c144f5752796ecf70d3398e18a41'),
 ('6f4397cad45e615146e9a74a49986ea6185bba29d8b282393ff65bb736ca2395',
  '1a85bbe9437b7615fd2ebd4d3a388871e40f0926782990380584257c91a19900'),
 ('e89af49784eefd85ba8c49e9b778be0219d705812b54cc324e5fa0492ef94eb9',
  '5192e0bcc28f4c827a64f1d87ce8c1a2ccb5eeb220fe09f1b37dbd0b7cbf9ff7'),
 ('c2763bf9ff33661b15c89927816ff217f376a14d47e12f305fb16728555739f7',
  '943ccb71d3238c8a4a533821d5b25b05b3129120d79115b425b457bfcbafbd5d'),
 ('1ff419dfcb40cc23ee3fe69a8c3d08e7e162575e2e523ac548b41254271a7803',
  '3388b2d4083301f5ad5833caa257bec664cc46dd2a4576e355f4efe397567888'),
 ('00a31d8395f5ca2776aa6186c4bb01fb51be659ef327456316dba800bb0b954e',
  'c09c4f0f29394b83b0028708fa60fe724262c8a070866cfadfa85e41d146932b'),
 ('b2c0c3480fea762574114c03f880c3aed04a30f9b545eff13f2addef910c2fed',
  'aae88e6c6993cfa22242d260f81b76df0705b17b494e1235d6df6d8ea28a28f7'),
 ('007931bff1cb1fd58abd9709d4b2f8221070f4bf63911979d8a39a77aa7afaa7',
  '530a99c74a9b00669226928b493edc08f2a454692075de914d67b50bfdf3669e'),
 ('924e9d6240d95b01c7a34644bd2dd54b6f9f107b9a13afd76f7664fea7872b1a',
  'b256af1c9933ac6741ab9b331a198d03bf6e9d50f730281110642483b254adaa'),
 ('1543495c5703c2495d7c8fdd8bb80cc4aa0de4817dae3b46f9e44f6409d55f02',
  '56f6e48ff350efb00c1c96a2317ea50fe8e4b2a535d2c3a02faad30b86f5e730'),
 ('43bc2efc2e1d0121c7d884b51df8706370162e2b5a40d7349b6801d1732606bd',
  'af4f265994872cfbd114459045d7cd62fc85568bafe454768d3cdc87315ef545'),
 ('d99bdf7f160c8db865e8bd4858e7f7c5304f621a380aab125100f50785afe954',
  '1bb237f95e4a3b0d73fac8f612cac0b47dd294b02d2e5bac973a93b9a23d0e2a'),
 ('685d475c726a728caa3423016ea5556d17e5d29c7101e4421e101d2addf85f86',
  'ac3f166e1def94adc6cfb4bebf39e412e25c491aae720dd4b9a2f8e9fc6ff5e3'),
 ('b65cf50aad70993378126afdf96655b15c845f55319a8812cf5806eaf3565c91',
  '6e28bacd20e7c33ad8d56adfdaba00bdfbc7261025c8c19c0764edea7521a055'),
 ('f2992726f1006c162b5b425565a2c0d6d422176d45cb8a65d2bd2cdb32a27cee',
  'e6409dd7cefb56931cde48c4f30de9cc67980107a300e3866fffbbba82ad104c'),
 ('63b8f19d668a4f7008507268e7d0e24007163cace313116885a9cf18c3af4939',
  '63a6c8db3c94a34dee31726dd03d85b5e5b6616ee49ccced20513e6282dda838'),
 ('7f28c4bc37d1d84e97a5d463ba27cbf10af9f6d68b3a0622ff590bbf72008365',
  '2fe685e272d8fbaa33b63c9c10c8eef170c72850aed384db7a422ef4482d4cb4'),
 ('465715db91922434302131fed6d791c2c69fc8c1dcd9e1d46a3d62eef493f3da',
  'befa0299ac5e0f08de9b57a1077ba32b5ea7d62cc67739584b60161294049829'),
 ('87625f5d42287a3b6f70f159735cdde342a914e5b5a8b0044ac1ab53299b9575',
  'e69a1d23dc17e061ebd0ae97f940473afebdfa50f5140d738810c607246761a9'),
 ('596938fdcbb8792dd98f136ae765d874c16aa3e88ef9cbd340136d3a4cfb1175',
  '7a8f64e2fb7e10f794c80613f864f3427d62e40de0184e5f122e82fc9946a933'),
 ('ac2f7715ee697bc46a384ea7b9c8c77dd80d54a7c1333ace9a2c3d557b095ecc',
  'aec9f6cc17740f4b0d02d55295a688eb19cb283e43d3f96ffa52906edb769d4d'),
 ('d834730bf9bcd3f28ae80b2b2dcf2df7fc2ac2a123c39430f785f02134ed8ccd',
  'c22f1374f727578695b71b81d7de63eb0b4540fedcff94e75826cad4623093ec'),
 ('287d81b1791d9dbbd2c884e637c42a3226ec79645b7290b61d9c1c5e53e758a6',
  '099c34102fa6351b9814b34f9be5f799e52e33209705cf54582eb418b638fec6'),
 ('b4d47fe177e80871b4a2c6ca3c8eefc33422cd9be27324348a90291b882ef22d',
  '9e477e20a68806401d55697b327124f7509b2b53a166fd77950dcd8477787202'),
 ('a5e88789d6fedc3dd9957bd051f1af9ddcc2cd6eb19aefde1502c4e023c1e0f6',
  '8ba31c16437a304ed68f61809dd8148b70e03bb5d348e22ae0caeff240b33b7d'),
 ('942abe6bf30a645f71b008c281cb37a48a26741a0929d1aa017e325214158467',
  'c7411337d0180d8c2829e298f462550de18c22edc373723015e229fa2f8fc187'),
 ('53d40f75cb943d5eb004e0888204db0940aaf6e15929b9e03e30c040f1671ba8',
  '26edf1e77b020bcbde1794050abc9d32e18dacc084cddecceb557d18cafc36b8'),
 ('26b4a932c04ad3612d1bdc9aafe673b13eaf85a8fee7b4d0c398275d4d871c8c',
  '16907d9744cb2d0f3e950bf65ef503ac58088a59532d09ddfa2ddcac98152e63'),
 ('f8f5fed6796daf72f0889ce2c17a908f26f63f3a7178a8c863bcd34311180aea',
  '43044afe549704eb3875fb6bf403983076479cb7725e97d430715e08fddee7ca'),
 ('461c8d67252bff7a9e21a8379d7e7395c23359119131e0706e1aca69313678be',
  '39d06f995897584b17ab6a4df9322a3610feb8ee46dce574904a4b226dd10053'),
 ('d5644e396535f0c61da3c565f8a170be7f8e2e0727979ebb37546bfbec2b1e51',
  '8463347ce05234c897f159a08f51ef0cdaaf9a2bcf3ff0d6ab700f750a7152a7'),
 ('8358792498004268242b176cde175dda0df52995ad5f76fd9834e9e9bd7e4241',
  '4b9df772fe1411c0f481fbacf4a6bfb076cea77b75c3656040e9087823c55b68'),
 ('609ee05c412d2108f679f88bb2ed1bf3f0c540b054700736647f3324881f99ea',
  '6922b49e265dc79dfde442a7c5507e215bf64276c2a637287ab835477804d466'),
 ('38366cd49cfcf405ac9f4c8b6ff236222d4d2a8fd1a27470fd53ee8fa734b108',
  '67f5b5b19cd7a39261d79e263e85ca623456dcec845b3c1490e187d87c033eea'),
 ('2a2d01f1cd9488d5cd49f2c5b410aecf25d9bbd91b74ec47f125438f943fb504',
  '37c87ede1e5e3225f39479f09d7787c38b5c313220bfb9ffe75cdecd42399ef5'),
 ('c139d175f4e4f4370353646292ef5503199dc06e99bb880d6bb5412764e76ba0',
  '654298fb5e12c323920f268a053d2a49ff8a8a00c338733cebeee33d125eca40')]
BOOK_SHA = "a42ce129b1726d01c20d1490f3a1d6da5cc4d738c29b6232547f64d20f7b2f4e"


def digest(text):
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def packed(value):
    return digest(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")))


def read_text(name):
    path = ROOT / name
    if not path.resolve().is_relative_to(ROOT.resolve()) or not path.is_file():
        raise ValueError(f"找不到課堂檔案或超出目錄範圍　{name}")
    return path.read_text(encoding="utf-8-sig")


def javascript_check():
    """只讓 Node 解析標準輸入。檢查的來源與剛比對的快照相同，不載入專案。"""
    node = shutil.which("node")
    if not node or Path(node).resolve().is_relative_to(ROOT.parent.resolve()):
        print("未找到可用的 Node.js，略過 JavaScript 語法檢查，無須另外安裝。")
        print("先完成比對和測試，再按 Ctrl+F5 載入網站。若沒有三張電影卡，按 F12，在 Console 記下第一個錯誤。")
        return True
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("NODE_")}
    for n in (33, 35):
        js = TARGETS[n]
        try:
            result = subprocess.run([node, "--check", "-"], env=env,
                                    input=read_text("server/static/" + js),
                                    encoding="utf-8", errors="replace", capture_output=True,
                                    timeout=10, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            print(f"{js} 語法檢查未完成，請保留錯誤訊息並請講師協助。{exc}")
            return False
        if result.returncode:
            detail = result.stderr.strip().replace("[stdin]", js)
            print(f"{js} 語法檢查失敗。回到 Notebook 05 第 {n} 格，核對括號、逗號和新片段。")
            print(detail[:700])
            print("請先保留故障稿。修正並審查來源格後，重新執行重建、--after、--check 和測試。")
            return False
    print("actions.js 與 render.js 語法檢查通過。仍需在瀏覽器驗收功能。")
    return True


def verify(mode):
    problems = []
    print(f"課堂專案　{ROOT}")
    if not ROOT.is_dir():
        raise ValueError("找不到 movie。請從 aisaclass 根目錄執行 classroom.cmd 2，在 workspace 的模組副本使用工具。")
    unknown = sorted(p.name for p in (ROOT / "notebooks").glob("*.ipynb")
                     if "notebooks/" + p.name not in EXPECTED and p.name != Path(NOTEBOOK).name)
    if unknown:
        problems.append("發現額外的 Notebook，請先將個人備份放到 movie 外　" + "、".join(unknown))

    book = json.loads(read_text(NOTEBOOK))
    cells = book.pop("cells")
    if len(cells) != len(CELL_SHA):
        raise ValueError("Notebook 格數已變。請先對照原版，保留格次與 id。")
    if packed(book) != BOOK_SHA:
        problems.append("Notebook 版本或 metadata 已變動。請比較原稿後再處理。")
    allowed = set() if mode == "start" else set(TARGETS) | DESCRIPTIONS
    changed, expect_after = [], {}
    for index, (cell, (hmeta, hsource)) in enumerate(zip(cells, CELL_SHA), 1):
        source = "".join(cell.pop("source")).replace("\r\n", "\n")
        if packed(cell) != hmeta:
            problems.append(f"第 {index} 格的 id、類型、metadata 或執行紀錄有變。")
        if digest(source) != hsource:
            changed.append(index)
            if index not in allowed:
                problems.append(f"第 {index} 格有不在本輪範圍內的修改。")
        if index in TARGETS:
            name = "server/static/" + TARGETS[index]
            header, _, content = source.partition("\n")
            if header.split() != ["%%writefile", "../" + name]:
                problems.append(f"第 {index} 格的寫入目標有變，應是 ../{name}。")
            expect_after[name] = digest(content.rstrip("\n") + "\n")

    stale_outputs = []
    for name, original in EXPECTED.items():
        actual = digest(read_text(name))
        if mode == "after" and name in expect_after:
            if actual != expect_after[name]:
                problems.append("產生檔和來源格不同步　" + name)
        elif actual != original:
            if mode == "start" and name in expect_after:
                stale_outputs.append(name)
            elif name in expect_after:
                problems.append("重建前產生檔已改動　" + name + "。若已重建，改用 --after。")
            else:
                problems.append("超出本輪修改範圍　" + name)

    print("Notebook 05 文字異動格　" + ("、".join(map(str, changed)) or "無"))
    if stale_outputs:
        # 只有回到原始來源、其餘原檔均吻合時，才能提示人工重建。
        for name in stale_outputs:
            print("網站產生檔與起點不同　" + name)
        if not problems:
            print("來源符合，僅網站產生檔不同步。尚未通過起點核對，未寫入任何檔案。")
            print("確認已取回本輪乾淨備份，且上述差異全是本輪重建結果。要保留的檔案先另存到 movie 外。")
            print("若有手動修改或不確定，請停止。確認可覆蓋後，才在這份 movie 內執行下列命令。")
            print(r"..\py.cmd build_modules.py")
            print("重建成功後再執行下列命令。看到「起點符合課堂版本」才繼續。")
            print(r"..\py.cmd ..\核對修改.py --start")
            return 1
    if mode != "start":
        for i, file in TARGETS.items():
            print(f"第 {i} 格　{file}　" + ("有修改" if i in changed else "未見修改"))
        if not set(TARGETS).issubset(changed):
            problems.append("三個指定來源格尚未全數更新，請確認是否已修改並存檔。")
        if not DESCRIPTIONS.intersection(changed):
            print("請檢查是否需補充相鄰說明。")
    if problems:
        if not changed and len(problems) == 1 and "尚未全數更新" in problems[0]:
            print("起點可用，尚未完成分享。請看第 32 頁的三格修改助手。")
        if any("metadata" in p or "執行紀錄" in p for p in problems):
            print("本題不用選核心或執行 Notebook 05。存檔可能會連帶修改執行紀錄。")
            print("將故障稿另存到 movie 外，關閉舊分頁。核對第 25 頁的本輪乾淨備份，取回 Notebook 05 後用 --start 核對。")
            print("若另有其他來源變更或無乾淨備份，先保存作品並請講師協助。")
        for problem in problems:
            print("請核對　" + problem)
        if mode == "start":
            print("起點尚未符合。先核對所選的備份與其他差異，暫時不要重建。")
        print("先保留副本，比對差異後再繼續。沒有覆蓋任何檔案。")
        return 1
    if mode == "after" and not javascript_check():
        return 1
    print({"start": "起點符合課堂版本。", "before": "修改範圍符合，請先人工查閱差異再重建。",
           "after": "三個產生檔對應目前的來源格。再執行 --check、既有測試與瀏覽器驗收。"}[mode])
    print("核對範圍限課堂原檔與 Notebook 清單。額外檔案、程式行為與網路活動請另查。")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    choices = parser.add_mutually_exclusive_group()
    choices.add_argument("--start", action="store_true", help="第 17 頁確認起始版，第 32 頁還原後複查")
    choices.add_argument("--after", action="store_true", help="第 31 頁，重建後比對")
    choices.add_argument("--before", action="store_true", help="第 31 頁，重建前檢查，等同預設選項")
    flags = parser.parse_args()
    try:
        sys.exit(verify("start" if flags.start else "after" if flags.after else "before"))
    except json.JSONDecodeError as error:
        print("Notebook 的 JSON 格式無法解析。請先停止，不要重建。", error)
        print("第 32 頁：另存故障稿到 movie 外，核對本輪變更，復原後用 --start 檢查起點。")
        print("請看「第一次使用.html」的復原步驟，不要直接修改 JSON。")
        sys.exit(2)
    except (OSError, TypeError, UnicodeError, ValueError, KeyError, AttributeError) as error:
        print("核對未完成，請檢查檔名、儲存格式及 Notebook 結構。", error)
        sys.exit(2)
