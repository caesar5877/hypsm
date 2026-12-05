"""Offline acceptance checks. No real model/API or private data is sent out."""
import hashlib
import io
import json
import pathlib
import socket
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode=True
import portable_runtime as runtime
import consult_local as client
import verify_financial_aid as policy
import doctor


class Response:
    is_redirect=False
    headers={'Content-Type':'text/html'}
    apparent_encoding='utf8'
    text='''<section class="alert">CSS Profile disruption: applicants are not penalized.</section>
    <main><h2>2027-28 Academic Year</h2><h3>Priority Deadlines</h3>
    <table><tr><th>Type</th><th>Regular Decision</th></tr>
    <tr><td>CSS Profile</td><td>February 1</td></tr></table></main>'''
    def raise_for_status(self):pass


class Acceptance(unittest.TestCase):
    def setUp(self):
        temporary=tempfile.TemporaryDirectory(prefix='consultant-acceptance-')
        self.addCleanup(temporary.cleanup)
        self.directory=pathlib.Path(temporary.name)
        cache=patch.object(policy,'CACHE_ROOT',self.directory/'policy-cache')
        cache.start();self.addCleanup(cache.stop)

    def fixture(self,year=2027):
        with patch.object(policy,'safe_url'),patch.object(policy.requests,'get',return_value=Response()):
            return policy.lookup('Harvard',year,'undergraduate','international','regular-decision')

    def test_family_multiturn_without_repeated_questions(self):
        first=runtime.prepare('照顾弟弟，怎样包装成领导力？',intent='family')
        self.assertEqual(first['route'],'clarify')
        second=runtime.prepare('不愿披露，也没有时间。',{'disclosure':'no','capacity':'none'},first['state'],'family')
        self.assertEqual(second['route'],'respect_privacy');self.assertEqual(second['missing'],[])
        third=runtime.prepare('接下来怎么办？',state=second['state'],intent='general')
        self.assertIn('Do not add tasks or activities.',third['persistent_constraints'])
        self.assertIn('Do not disclose or repackage family care.',third['persistent_constraints'])

    def test_financial_multiturn_only_missing_fields(self):
        first=runtime.prepare('助学金截止日？',{'applicant':'international'},intent='financial')
        self.assertNotIn('applicant',first['missing'])
        second=runtime.prepare('Yale，2027本科，EA。',{'school':'Yale','entry_year':2027,'level':'undergraduate','round':'early-action'},first['state'],'financial')
        self.assertEqual(second['route'],'verify_official');self.assertEqual(second['missing'],[])

    def test_non_deadline_question_does_not_require_round(self):
        result=runtime.prepare('资助申请资格？',{'school':'Yale','entry_year':2027,'level':'undergraduate','applicant':'international'},intent='financial')
        self.assertEqual(result['route'],'verify_official')

    def test_explicit_user_correction_replaces_year(self):
        result=runtime.prepare('更正为2028年',{'entry_year':2028},{'facts':{'entry_year':2027}},'general')
        self.assertEqual(result['facts']['entry_year'],2028)

    def test_bad_fact_types_not_silently_accepted(self):
        for facts in [{'entry_year':'next year'},{'entry_year':True},{'school':['Yale']},{'capacity':'maybe'}]:
            with self.assertRaises(ValueError):runtime.prepare('问题',facts,intent='general')

    def test_retrieval_matches_release_golden_ids(self):
        golden=json.loads((runtime.ROOT/'references/portability-retrieval.json').read_text(encoding='utf8'))
        for case in golden:
            actual=runtime.search(case['query'],case['limit'])
            self.assertEqual([item['id'] for item in actual],case['expected_ids'])
            for item in actual:self.assertTrue((runtime.ROOT/item['file']).is_file())

    def test_explicit_group_filter_excludes_other_materials(self):
        self.assertTrue(all(item['id'].startswith('YF-') for item in runtime.search('数学',4,'YF')))

    def test_unknown_school_requires_official_search(self):
        self.assertEqual(policy.lookup('Unregistered College',2027,'undergraduate','international')['status'],'official_source_required')
        self.assertEqual(policy.lookup('Not Harvard',2027,'undergraduate','international')['status'],'official_source_required')

    def test_missing_fields_do_not_call_network(self):
        with patch.object(policy.requests,'get') as fetch:
            self.assertEqual(policy.lookup(None,None,None,None)['status'],'clarification_required')
            fetch.assert_not_called()

    def test_other_degree_requires_program_specific_source(self):
        self.assertEqual(policy.lookup('Yale',2027,'graduate','international')['status'],'official_source_required')

    def test_wrong_year_not_promoted(self):
        result=self.fixture(2028)
        self.assertEqual(result['status'],'year_unconfirmed')

    def test_original_date_and_notice_preserved(self):
        result=self.fixture()
        self.assertEqual(result['status'],'official_page_with_matching_academic_year')
        self.assertEqual(result['deadline_tables'][0]['rows'][1][1],'February 1')
        self.assertIn('not penalized',result['site_notices'][0])

    def test_cache_external_and_not_overwritten(self):
        first=self.fixture();second=self.fixture(2028)
        self.assertNotEqual(first['source_text_file'],second['source_text_file'])
        source=pathlib.Path(first['source_text_file'])
        self.assertTrue(source.is_relative_to(self.directory))
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),first['source_sha256'])

    def test_domain_and_private_addresses_rejected(self):
        with self.assertRaises(ValueError):policy.safe_url('https://evil.test/','yale.edu')
        with patch.object(socket,'getaddrinfo',return_value=[(None,None,None,None,('127.0.0.1',443))]):
            with self.assertRaises(ValueError):policy.safe_url('https://finaid.yale.edu/','yale.edu')

    def test_cross_domain_redirect_never_fetched(self):
        response=Response();response.is_redirect=True;response.headers={'Location':'https://evil.test/'}
        with patch.object(socket,'getaddrinfo',return_value=[(None,None,None,None,('8.8.8.8',443))]),patch.object(policy.requests,'get',return_value=response) as fetch:
            with self.assertRaises(ValueError):policy.lookup('Yale',2027,'undergraduate','international')
            self.assertEqual(fetch.call_count,1)

    def test_local_adapter_persists_history_and_uses_configured_model(self):
        session=self.directory/'conversation.json'
        captured=[]
        def respond(request,timeout):
            captured.append(json.loads(request.data))
            return io.BytesIO(json.dumps({'choices':[{'finish_reason':'stop','message':{'content':'测试用完整回答'}}]}).encode())
        with patch.object(client.urllib.request,'urlopen',side_effect=respond):
            for question in ['数学营取舍','再考虑休息时间']:
                result=client.consult(question,endpoint='http://example.test/v1',model='receiver-selected-model',session=session,intent='general')
                self.assertTrue(result['model_called'])
        self.assertEqual(captured[0]['model'],'receiver-selected-model')
        self.assertEqual([m['role'] for m in captured[1]['messages']],['system','user','assistant','user'])
        self.assertIn('Current normalized consultation packet',captured[0]['messages'][0]['content'])

    def test_failed_official_lookup_does_not_call_model(self):
        facts={'school':'Yale','entry_year':2027,'level':'undergraduate','applicant':'international','round':'early-action'}
        with patch.object(policy,'lookup',side_effect=policy.requests.Timeout('test offline')),patch.object(client.urllib.request,'urlopen') as model:
            result=client.consult('资助截止日',facts=facts,intent='financial')
        self.assertEqual(result['route'],'official_source_pending');model.assert_not_called()

    def test_incomplete_model_reply_not_accepted(self):
        reply={'choices':[{'finish_reason':'length','message':{'content':'unfinished'}}]}
        with patch.object(client.urllib.request,'urlopen',return_value=io.BytesIO(json.dumps(reply).encode())):
            with self.assertRaises(ValueError):client.consult('数学营',endpoint='http://example.test/v1',model='configured',intent='general')

    def test_doctor_detects_modified_runtime_file(self):
        root=self.directory/'copy';root.mkdir();(root/'runtime.py').write_text('changed',encoding='utf8')
        (root/'requirements.txt').write_text('',encoding='utf8')
        manifest={'version':'test','files':{'runtime.py':hashlib.sha256(b'original').hexdigest()}}
        (root/'manifest.json').write_text(json.dumps(manifest),encoding='utf8')
        with patch.object(doctor,'ROOT',root): result=doctor.check()
        self.assertEqual(result['status'],'not_ready')
        self.assertTrue(any(item['error']=='hash_mismatch' for item in result['integrity_errors']))

    def test_doctor_detects_unlisted_source_injection(self):
        root=self.directory/'injected';root.mkdir();(root/'extra.md').write_text('new source',encoding='utf8')
        (root/'requirements.txt').write_text('',encoding='utf8')
        (root/'manifest.json').write_text(json.dumps({'version':'test','files':{'requirements.txt':hashlib.sha256(b'').hexdigest()}}),encoding='utf8')
        with patch.object(doctor,'ROOT',root):result=doctor.check()
        self.assertTrue(any(item['file']=='extra.md' and item['error']=='unlisted_file' for item in result['integrity_errors']))


if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Acceptance)
    result=unittest.TextTestRunner(verbosity=1).run(suite)
    print(json.dumps({'version':runtime.VERSION,'tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'status':'pass' if result.wasSuccessful() else 'fail'}))
    sys.exit(0 if result.wasSuccessful() else 1)
