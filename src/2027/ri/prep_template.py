"""Copy web_template.html to S/web/template.html with the shared 2027 page fixes (tools/apply_page_text.py in the site repo:
non-VA intro wording, two-column intro links, doctype/viewport head, region strip pinned to the bottom of the day cell)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from apply_page_text import patch
from cfg import C,NAME,STATE
S=sys.argv[1]
t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"web_template.html")).read()
open(f"{S}/web/template.html","w").write(patch(t,STATE,C["COAST"],C.get("AREA",NAME)))
print("template ok")
