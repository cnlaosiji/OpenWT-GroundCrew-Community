# SPDX-License-Identifier: GPL-3.0-only
"""Offline tests. All temporary payloads stay below this test directory."""
import copy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import publish as tool

ROOT = Path(__file__).resolve().parent


def raw(doc):
    return json.dumps(doc, ensure_ascii=False).encode("utf-8")


def zip_at(path, files):
    with ZipFile(path, "w") as archive:
        for name, data in files.items():
            archive.writestr(name, data)


class PublishTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(dir=ROOT)
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.plan = self.base / "plan.json"
        self.out = self.base / "result"
        self.src = self.base / "custom name.zip"
        self.manifest = dict(id="demo.mod", name="示例", apiVersion=2, version="1.2.3",
                             description="多行\n说明", dependencies=[], category="版本补丁")
        self.row = dict(zip=self.src.name, author="作者", buildId="2.63.0.32-9501ac2dfa2269b3",
                        tags=["AI", "陆战"], mirrors=[dict(provider="网盘", url="https://example.com/sample")])
        self.spec = dict(repository="example/my-mods", mods=[self.row])
        self.native()

    def native(self):
        zip_at(self.src, {"mod.json": raw(self.manifest)})

    def fire(self):
        self.manifest["id"] = "wop.fc"
        self.row["adapter"] = "bridge.zip"
        policy = b"// test only"
        zip_at(self.src, {"mod.json": raw(self.manifest), "scripts/policy_common.das": policy})
        self.payload = raw(dict(version="1.2.3", policy=dict(sha256=tool.sha(policy))))
        self.meta = dict(schema=1, kind="groundcrew.session-adapter", id="wop.fc", version="1.2.3",
                         buildId=self.row["buildId"], modSha256=tool.sha(self.src.read_bytes()),
                         policySha256=tool.sha(policy), payload="session-patches.json",
                         payloadSha256=tool.sha(self.payload))
        self.adapter()

    def adapter(self):
        zip_at(self.base / "bridge.zip", {"adapter.json": raw(self.meta),
                                          "session-patches.json": self.payload})

    def publish(self):
        self.plan.write_bytes(raw(self.spec))
        tool.publish(self.plan, self.out)
        data = (self.out / tool.INDEX).read_bytes()
        self.assertFalse(data.startswith(b"\xef\xbb\xbf"))
        self.assertLessEqual(len(data), 256 * 1024)
        return json.loads(data)

    def reject(self):
        with self.assertRaises((ValueError, OSError, RuntimeError)):
            self.publish()
        self.assertFalse(self.out.exists())
        self.assertFalse(list(self.base.glob(".groundcrew-*")))

    def test_native_fields_exact(self):
        doc = self.publish()
        self.assertEqual(set(doc), {"schema", "repository", "product", "mods"})
        self.assertEqual((doc["product"], doc["schema"]), ("OpenWT-GroundCrew-Mods", 1))
        item, = doc["mods"]
        self.assertEqual(set(item), set("id name author version apiVersion buildId description tags files mirrors".split()))
        self.assertEqual(item["name"], "示例")
        self.assertEqual(item["description"], "多行\n说明")
        self.assertEqual(item["mirrors"], self.row["mirrors"])
        data = self.src.read_bytes()
        self.assertEqual(item["files"], [dict(role="mod", file="demo.mod.zip", size=len(data),
                                               sha256=sha256(data).hexdigest())])
        self.assertEqual((self.out / "demo.mod.zip").read_bytes(), data)
        self.assertEqual(len(list(self.out.iterdir())), 2)

    def test_overrides_and_empty_lists(self):
        self.row.update(name="新名称", description="新说明", tags=[], mirrors=[])
        item, = self.publish()["mods"]
        self.assertEqual((item["name"], item["description"], item["tags"], item["mirrors"]),
                         ("新名称", "新说明", [], []))

    def test_repo_homepage(self):
        self.spec["repository"] = "https://github.com/Example/Repo/"
        self.assertEqual(self.publish()["repository"], "Example/Repo")

    def test_bad_repository(self):
        for repo in ("owner", "a/b/c", "https://evil.example.com/owner/repo",
                     "https://github.com/org/repo/releases", "x/..", "a/b?token=1"):
            with self.subTest(repo=repo):
                self.spec["repository"] = repo
                self.reject()

    def test_no_override_protocol(self):
        for field in ("id", "version", "apiVersion", "files", "url", "category", "kind", "trusted", "install"):
            with self.subTest(field=field):
                self.row[field] = "override"
                self.reject()
                del self.row[field]

    def test_empty_and_too_many_mods(self):
        for qty in (0, 129):
            self.spec["mods"] = [self.row] * qty
            self.reject()

    def test_duplicate_id_no_partial_output(self):
        self.spec["mods"].append(copy.deepcopy(self.row))
        self.reject()

    def test_missing_fields(self):
        for field in ("zip", "author", "buildId"):
            saved = self.row.pop(field)
            self.reject()
            self.row[field] = saved

    def test_limits(self):
        for field, value in (("name", "文"*97), ("author", "a"*97), ("description", "x"*2001),
                             ("buildId", "a"*129), ("author", ""), ("tags", ["t"*25]),
                             ("tags", ["one", "ONE "]), ("tags", [""] ), ("tags", list(map(str,range(13)))),
                             ("mirrors", self.row["mirrors"]*7), ("mirrors", {})):
            with self.subTest(field=field):
                self.spec["mods"] = [{**self.row, field: value}]
                self.reject()

    def test_inclusive_text_limits(self):
        self.row.update(name="名"*96, author="作"*96, description="说"*2000, buildId="A"*128,
                        tags=[f"{i:024d}" for i in range(12)],
                        mirrors=[dict(provider="test", url=f"https://mirror.example.com/{i}") for i in range(6)])
        self.assertEqual(len(self.publish()["mods"][0]["mirrors"]), 6)

    def test_mirror_security(self):
        for url in ("http://example.com", "file:///tmp", "https://me@example.com/", "https://a:b@host.org/",
                    "https://localhost", "https://localhost.", "https://x.localhost", "https://printer.local",
                    "https://127.0.0.1", "https://127.1", "https://0x7f000001", "https://10.0.0.8",
                    "https://[::1]", "https://[::ffff:127.0.0.1]", "https://[fe80::1]",
                    "https://host.test:65536", "https://x.test/\n", "https://x.test/%0A",
                    "https://host.test\\@localhost", "https://%31%32%37.0.0.1", "https://localhost:9876"):
            with self.subTest(url=url):
                self.row["mirrors"][0]["url"] = url
                self.reject()

    def test_only_public_dns_default_port(self):
        for url in ("https://8.8.8.8/share", "https://[2606:4700:4700::1111]/",
                    "https://[v1.example.com]/", "https://127.0.0.1.", "https://example.com:8443/",
                    "https://example.com:80", "https://example.com:", "https://example.invalid",
                    "https://cdn.internal", "https://localhost.example.org", "https://host.lan",
                    "https://me:pw@example.org/", "https://single", "https://hello.123"):
            with self.subTest(url=url):
                self.row["mirrors"][0]["url"] = url
                self.reject()
        self.row["mirrors"][0]["url"] = "https://pan.example.com:443/share?q=abc"
        self.assertEqual(self.publish()["mods"][0]["mirrors"], self.row["mirrors"])

    def test_mirror_utf16_limits(self):
        prefix = "https://pan.example.com/"
        link = prefix + "x"*(2048-len(prefix)-2) + "🌏"
        self.row["mirrors"] = [dict(provider="🌏"*20+"字", url=link)]
        self.reject()
        self.row["mirrors"] = [dict(provider="🌏"*20, url=link+"x")]
        self.reject()
        self.row["mirrors"] = [dict(provider="🌏"*20, url=link)]
        self.assertEqual(self.publish()["mods"][0]["mirrors"],self.row["mirrors"])

    def test_utf16_fields(self):
        for field, value in (("author","🌏"*48+"1"), ("description","🌏"*1000+"x"),
                             ("author"," \t"),("description","bad\u0085data")):
            self.spec["mods"]=[{**self.row,field:value}]
            self.reject()
        self.row.update(author="🌏"*48,description="🌏"*1000)
        self.spec["mods"]=[self.row]
        self.assertEqual(self.publish()["mods"][0]["author"], "🌏"*48)

    def test_identifier_and_numeric_version_boundaries(self):
        for bad in ("x","a"*129,"a-b","core","foo.","foo..bar"):
            self.manifest["id"]=bad
            self.native()
            self.reject()
        for bad in ("１.２.３","1.2.3.4","1.2.x"," 1.2.3","1.2.-3"):
            self.manifest.update(id="ab",version=bad)
            self.native()
            self.reject()
        self.manifest.update(id="a"*128,version="01.65535.0")
        self.native()
        self.assertEqual(self.publish()["mods"][0]["version"],"01.65535.0")

    def test_mirror_fields(self):
        for bad in ({"provider": "no URL"}, {"provider": "", "url": "https://abc.org"},
                    {"provider": "测试", "url": "https://abc.org", "token": "x"}):
            self.row["mirrors"] = [bad]
            self.reject()

    def test_unsafe_id(self):
        for bad in ("core.foo", "..", "a/b", "../a", "COM1", "nul", "aux.x", "demo..mod", "x\\y"):
            self.manifest["id"] = bad
            self.native()
            self.reject()

    def test_invalid_version_api(self):
        for field, value in (("version", "1.0"), ("version", "1.2.3-beta"), ("version", 123),
                             ("apiVersion", 1), ("apiVersion", "2"), ("apiVersion", 2.0)):
            zip_at(self.src, {"mod.json":raw({**self.manifest, field:value})})
            self.reject()

    def test_nonroot_unsafe_and_corrupt_zip(self):
        for bad in ({"dir/mod.json": raw(self.manifest)}, {"mod.json":raw(self.manifest),"../x":b"x"},
                    {"mod.json":raw(self.manifest),"MOD.JSON":b"{}"},
                    {"mod.json":b'{"id":"a","id":"b"}'}):
            zip_at(self.src, bad)
            self.reject()
        self.src.write_bytes(b"not ZIP")
        self.reject()

    def test_crc_failure(self):
        self.src.write_bytes(self.src.read_bytes().replace(b"demo.mod", b"demo.bad"))
        self.reject()

    def test_size_limit(self):
        with self.src.open("r+b") as f:
            f.truncate(134217729)
        self.reject()

    def test_actual_oversize_index(self):
        self.spec["mods"] = []
        for i in range(50):
            name = f"m{i}.zip"
            zip_at(self.base/name, {"mod.json": raw({**self.manifest,"id":f"demo.m{i}"})})
            self.spec["mods"].append({**self.row, "zip":name, "description":"大"*2000})
        with self.assertRaisesRegex(ValueError,"256 KiB"):
            self.publish()
        self.assertFalse(self.out.exists())

    def test_absolute_input_refused(self):
        for path in (str(self.src.resolve()), r"\\host\share\file.zip", "https://example.org/mod.zip"):
            self.row["zip"] = path
            self.reject()

    def test_adapter_forbidden_elsewhere(self):
        self.row["adapter"] = self.src.name
        self.reject()

    def test_fire_requires_adapter(self):
        self.fire()
        del self.row["adapter"]
        self.reject()

    def test_fire_pair(self):
        self.fire()
        item, = self.publish()["mods"]
        self.assertEqual([(f["role"],f["file"]) for f in item["files"]],
                         [("mod","wop.fc.zip"),("adapter","wop.fc.adapter.zip")])

    def test_fire_mismatch(self):
        self.fire()
        for key in ("id","version","buildId","modSha256","policySha256","payloadSha256","kind","payload"):
            with self.subTest(key=key):
                original=self.meta[key]
                self.meta[key]="wrong"
                self.adapter()
                self.reject()
                self.meta[key]=original

    def test_attachment_name_collision(self):
        self.fire()
        zip_at(self.base/"collision.zip",{"mod.json":raw({**self.manifest,"id":"wop.fc.adapter"})})
        self.spec["mods"].append({**self.row,"zip":"collision.zip"})
        del self.spec["mods"][-1]["adapter"]
        self.reject()

    def test_same_existing_output(self):
        self.publish()
        before = {p.name:p.read_bytes() for p in self.out.iterdir()}
        with self.assertRaises(ValueError):
            self.publish()
        self.assertEqual(before,{p.name:p.read_bytes() for p in self.out.iterdir()})

    def test_duplicate_plan_field(self):
        self.plan.write_bytes(b'{"repository":"a/b","repository":"c/d","mods":[]}')
        with self.assertRaisesRegex(ValueError,"重复"):
            tool.publish(self.plan,self.out)

    def test_rename_failure_cleanup(self):
        with patch.object(Path,"rename",side_effect=OSError("denied")):
            self.reject()

    def test_legacy_only_ignores_zip_profile(self):
        self.manifest["authorUrl"] = "https://example.com/unrequested"
        self.native()
        legacy = self.publish()
        self.assertNotIn("authorUrl", legacy["mods"][0])
        self.assertFalse((self.out / tool.INDEX_V2).exists())
        self.assertEqual({p.name for p in self.out.iterdir()}, {"demo.mod.zip", "groundcrew-mods.json"})

    def test_only_selected_mod_gets_profile(self):
        self.spec["mods"].append(dict(self.row, zip="second.zip", author="松山猫",
                                      authorUrl="https://space.bilibili.com/45818767"))
        zip_at(self.base / "second.zip", {"mod.json":raw(dict(self.manifest, id="demo.second"))})
        v1 = self.publish()
        v2_raw = (self.out / "groundcrew-mods-v2.json").read_bytes()
        self.assertFalse(v2_raw.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b'"authorUrl":', (self.out / tool.INDEX).read_bytes())
        v2 = json.loads(v2_raw.decode("utf-8"))
        self.assertEqual(v2["schema"],2)
        self.assertEqual(v2["product"],"OpenWT-GroundCrew-Mods")
        self.assertNotIn("authorUrl",v2["mods"][0])
        self.assertEqual(v2["mods"][1].pop("authorUrl"),self.spec["mods"][1]["authorUrl"])
        v2["schema"]=1
        self.assertEqual(v2,v1)
        self.assertEqual(len(list(self.out.iterdir())),4)
        for row,source in zip(v1["mods"],self.spec["mods"]):
            self.assertEqual((self.out / row["files"][0]["file"]).read_bytes(),
                             (self.base / source["zip"]).read_bytes())

    def test_profile_only_change_leaves_v1_byte_identical(self):
        self.publish()
        old=(self.out/tool.INDEX).read_bytes()
        self.out=self.base/"second"
        self.row["authorUrl"]="https://example.org/u#about"
        self.publish()
        self.assertEqual(old,(self.out/tool.INDEX).read_bytes())

    def test_author_url_fragment_and_query(self):
        link="https://creator.example.org:443/u?tab=video&sort=1#作品%20目录"
        self.row["authorUrl"]=link
        self.publish()
        result=json.loads((self.out/tool.INDEX_V2).read_bytes())
        self.assertEqual(result["mods"][0]["authorUrl"],link)

    def test_author_url_invalid_type_empty_or_not_https(self):
        for value in (None, False, {}, [], 443, "", " ", "https:", "http://sample.org/u",
                      "//space.bilibili.com/123", "mailto:me@example.com", "javascript:bad",
                      "https://example.org:80/x", "https://example.org:8443/x",
                      "https://user:pass@example.org/", "https://@example.org/",
                      "https://user%40host.example.org/"):
            with self.subTest(value=value):
                self.row["authorUrl"]=value
                self.reject()

    def test_author_url_non_public_destination(self):
        for host in ("127.0.0.1", "127.1", "0x7f000001", "8.8.8.8", "192.168.0.1",
                     "[::1]", "[2606:4700:4700::1111]", "localhost", "server", "my.local",
                     "node.internal", "node.localhost", "x.home.arpa", "host.invalid"):
            with self.subTest(host=host):
                self.row["authorUrl"]="https://"+host+"/u"
                self.reject()

    def test_author_url_unsafe_characters(self):
        for bad in ("\\", "\x00", "\x0a", "\x7f", "\x85", " ", "%00", "%0d", "%5C", "%5c",
                    "%E2%80%AE", "%D8%9C", "%E2%81%A9", "\u061c", "\u200e", "\u200f",
                    *(chr(n) for n in range(0x202a,0x202f)),
                    *(chr(n) for n in range(0x2066,0x206a))):
            with self.subTest(bad=repr(bad)):
                self.row["authorUrl"]="https://example.org/profile#"+bad+"abc"
                self.reject()

    def test_author_url_utf16_limit(self):
        prefix="https://example.org/u#"
        link=prefix+"x"*(2048-len(prefix)-2)+"🌍"
        self.row["authorUrl"]=link+"x"
        self.reject()
        self.row["authorUrl"]=link
        self.publish()
        self.assertEqual(json.loads((self.out/tool.INDEX_V2).read_bytes())["mods"][0]["authorUrl"],link)

    def test_no_extra_access_or_trust_fields(self):
        for key in ("authorURL", "homepage", "verified", "authorLinks", "profileUrl"):
            with self.subTest(key=key):
                self.spec["mods"]=[dict(self.row, authorUrl="https://example.org/", **{key:True})]
                self.reject()

    def test_v2_overflow_is_atomic(self):
        self.row["authorUrl"]="https://example.org/"+"x"*1000
        with patch.object(tool, "MAX_INDEX", 800):
            with self.assertRaisesRegex(ValueError, "groundcrew-mods-v2.json"):
                self.publish()
        self.assertFalse(self.out.exists())
        self.assertFalse(list(self.base.glob(".groundcrew-*")))

    def test_paired_profile_reuses_both_files(self):
        self.fire()
        self.row["authorUrl"]="https://space.bilibili.com/45818767"
        v1=self.publish()
        v2=json.loads((self.out/tool.INDEX_V2).read_bytes())
        self.assertEqual(len(v2["mods"]),1)
        self.assertEqual(v2["mods"][0]["files"],v1["mods"][0]["files"])
        self.assertEqual([p["role"] for p in v2["mods"][0]["files"]],["mod","adapter"])
        self.assertEqual(v2["mods"][0]["authorUrl"],self.row["authorUrl"])
        self.assertNotIn("authorUrl",v1["mods"][0])
        self.assertEqual((self.out/"wop.fc.adapter.zip").read_bytes(),(self.base/"bridge.zip").read_bytes())

    def test_real_cli_from_another_directory(self):
        self.plan.write_bytes(raw(self.spec))
        cmd=[sys.executable,"-B",str(ROOT/"publish.py"),"--plan",str(self.plan),"--out",str(self.out)]
        result=subprocess.run(cmd,cwd=ROOT,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertNotEqual(subprocess.run(cmd,cwd=ROOT,capture_output=True).returncode,0)


if __name__ == "__main__":
    unittest.main()
