from pathlib import Path
import pytest
from moneyprint_kb.core import index,resolve,search

def fixture(root):
 (root/'REGISTRY').mkdir(); (root/'REGISTRY/SKILL-REGISTRY.yaml').write_text('skills:\\n  - id: skill.demo\\n    name: Demo\\n    path: guide.md\\n    aliases: [demo skill]\\n',encoding='utf8'); (root/'FOLDER-ROUTES.yaml').write_text('domains: []',encoding='utf8'); (root/'guide.md').write_text('# JWT Security\\nJWT authentication validates signed tokens.\\n',encoding='utf8')

def test_registry_alias_and_search(tmp_path):
 fixture(tmp_path); db=tmp_path/'.mpkb/test.sqlite3'; index(tmp_path,db)
 assert resolve(tmp_path,'demo skill')['resource_id']=='skill.demo'
 assert search(db,'JWT authentication')[0]['path']=='guide.md'
 assert index(tmp_path,db)['indexed_or_updated']==0

def test_reject_path_traversal(tmp_path):
 (tmp_path/'REGISTRY').mkdir(); (tmp_path/'REGISTRY/SKILL-REGISTRY.yaml').write_text('skills:\\n  - id: bad\\n    path: ../secret.md\\n',encoding='utf8'); (tmp_path/'FOLDER-ROUTES.yaml').write_text('domains: []')
 with pytest.raises(ValueError): resolve(tmp_path,'bad')
