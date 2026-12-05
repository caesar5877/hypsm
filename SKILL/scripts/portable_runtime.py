"""Provider-independent consultation planning and deterministic bundled retrieval."""
import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSION = '1.0.4'
FIELDS = {'school', 'entry_year', 'level', 'applicant', 'round', 'disclosure', 'capacity'}


def read_jsonl(path):
    with path.open(encoding='utf8') as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def terms(query):
    result = set()
    for term in re.findall(r'[a-z0-9_-]+|[\u4e00-\u9fff]{2,}', query.lower()):
        if re.fullmatch(r'[\u4e00-\u9fff]{5,}', term):
            result.update(term[i:i+2] for i in range(len(term)-1))
        else:
            result.add(term)
    return sorted(result)


def search(query, limit=6, group=None):
    """Stable score/order on identical release and query; return original context."""
    tokens = terms(query)
    if not tokens:
        return []
    contexts = {item['id']: item for item in read_jsonl(ROOT/'references/full-read/context.jsonl')}
    ranked = []
    for record in read_jsonl(ROOT/'references/full-read/records.jsonl'):
        if group and record['group'] != group:
            continue
        original = contexts.get(record['id'], {})
        text = ' '.join(str(record.get(k, '')) for k in ['summary', 'insight', 'quote', 'topic'])
        text += ' '+original.get('text', '')
        score = sum(min(text.lower().count(token), 5) for token in tokens)
        if score:
            ranked.append({'id':record['id'], 'kind':'group', 'score':score,
                'file':'references/full-read/context.jsonl', 'analysis':record,
                'original':original.get('text', ''), 'speaker_class':original.get('speaker'),
                'before':original.get('before', []), 'after':original.get('after', [])})
    if not group:
        paths = [ROOT/'references/casebook.md']
        paths += sorted((ROOT/'references/websites').glob('*.md'))
        paths += sorted((ROOT/'references/external').glob('*.md'))
        for path in paths:
            if path.name in {'index.md', 'README.md'}:
                continue
            content = path.read_text(encoding='utf8')
            starts = [m.start() for m in re.finditer(r'(?m)^## ', content)] or [0]
            for number, start in enumerate(starts):
                end = starts[number+1] if number+1 < len(starts) else len(content)
                text = content[start:end]
                # Bound each model-analysis passage; full file remains available to the agent.
                score = sum(min(text.lower().count(token), 5) for token in tokens)
                if score:
                    relative = path.relative_to(ROOT).as_posix()
                    ranked.append({'id':relative+'#'+str(number+1),
                        'kind':'case' if path.name=='casebook.md' else path.parent.name,
                        'score':score, 'file':relative,
                        'line':content.count('\n', 0, start)+1,
                        'analysis_excerpt':text[:5000], 'excerpt_truncated':len(text)>5000,
                        'source_instruction':'Model analysis, not original quotation. Open the cited snapshot/source and context before attribution.'})
        originals=sorted((ROOT/'references/websites/snapshots').rglob('*.txt'))
        catalog=json.loads((ROOT/'references/external/source-catalog.json').read_text(encoding='utf8'))
        originals += [ROOT/'references/external'/entry['text_file'] for entry in catalog]
        for path in originals:
            content=path.read_text(encoding='utf8')
            for offset in range(0,len(content),2300):
                text=content[offset:offset+2500]
                score=sum(min(text.lower().count(token),5) for token in tokens)
                if score:
                    relative=path.relative_to(ROOT).as_posix()
                    ranked.append({'id':relative+'@'+str(offset),'kind':'original','score':score,
                        'file':relative,'character_offset':offset,'original_excerpt':text,
                        'source_instruction':'Contiguous source excerpt; check surrounding text for attribution and context. ASR can contain errors.'})
    return sorted(ranked, key=lambda item:(-item['score'], item['id']))[:max(1, min(limit, 20))]


def prepare(question, facts=None, state=None, intent=None, query=None):
    if not isinstance(question, str) or not question.strip():
        raise ValueError('question must be non-empty text')
    state = dict(state or {})
    known = dict(state.get('facts', {}))
    updates = facts or {}
    if not isinstance(updates, dict) or set(updates)-FIELDS:
        raise ValueError('Unsupported facts; use the documented normalized fact keys')
    known.update(updates)
    for key in ('school','level','applicant','round'):
        if known.get(key) is not None and not isinstance(known[key],str):
            raise ValueError(key+' must be text')
    if known.get('disclosure') not in (None, 'unknown', 'yes', 'no'):
        raise ValueError('disclosure must be yes, no, or unknown')
    if known.get('capacity') not in (None, 'unknown', 'none', 'available'):
        raise ValueError('capacity must be none, available, or unknown')
    if known.get('entry_year') is not None and (isinstance(known['entry_year'], bool) or not isinstance(known['entry_year'], int)):
        raise ValueError('entry_year must be an integer, not an inferred year string')
    financial = re.search(r'奖学金|助学金|资助|scholarship|financial\s+aid', question, re.I)
    family = re.search(r'照顾|照看|照护|照料|家庭责任|care for|look after|babysit', question, re.I)
    if intent is None:
        intent = 'financial' if financial else 'family' if family else state.get('pending_intent', 'general')
    if intent not in {'general', 'family', 'financial'}:
        raise ValueError('intent must be general, family, or financial')
    # Only explicit user statements are normalized automatically; other facts come from the agent.
    if intent=='family':
        if re.search(r'不愿.*披露|不想.*披露|不公开|do not.*disclos|does not.*disclos', question, re.I):
            known['disclosure']='no'
        if re.search(r'没有.*时间|没.*余力|没有余力|no spare time|no extra time', question, re.I):
            known['capacity']='none'
    result={'version':VERSION, 'intent':intent, 'facts':known, 'missing':[],
            'evidence':[], 'reply':None, 'allowed_actions':[]}
    if intent=='family':
        if known.get('disclosure')=='no':
            result.update(route='respect_privacy', reply='尊重学生不披露家庭情况的选择，不把照护写入申请或包装成领导力。只讨论学生愿意公开的既有经历；没有余力时不增加任务。', allowed_actions=['existing_public_experiences_only'])
        else:
            missing=[key for key in ('disclosure','capacity') if known.get(key) in (None,'unknown')]
            result['missing']=missing
            if missing:
                questions={'disclosure':'学生是否愿意把这段经历用于申请？', 'capacity':'希望保持现状，还是有余力考虑其他安排？'}
                result.update(route='clarify', reply='已有的家庭责任值得尊重。'+''.join(questions[key] for key in missing), allowed_actions=['ask_missing_only'])
            else:
                result.update(route='consult', allowed_actions=['no_new_tasks'] if known['capacity']=='none' else ['consent_bounded_options'])
    elif intent=='financial':
        deadline=bool(re.search(r'截止|deadline',question,re.I)) or state.get('deadline_question',False)
        required=['school','entry_year','level','applicant']+(['round'] if deadline else [])
        missing=[key for key in required if known.get(key) in (None,'','unknown')]
        result['missing']=missing
        if missing:
            names={'school':'学校','entry_year':'入学年份','level':'学历/项目','applicant':'申请人身份类别','round':'申请轮次'}
            result.update(route='clarify',reply='核查所需信息尚缺：'+'、'.join(names[key] for key in missing)+'。请只补充这些类别信息，无需姓名、证件或税表。',allowed_actions=['ask_missing_only'])
        else:
            result.update(route='verify_official',allowed_actions=['retrieve_target_year_official_source_before_policy_answer'])
        state['deadline_question']=deadline
    else:
        result.update(route='consult', allowed_actions=['framework_options_with_source_limits'])
    if result['route']=='consult':
        result['evidence']=search(query or question)
    if known.get('disclosure')=='no':
        result['persistent_constraints']=['Do not disclose or repackage family care.']
    else:
        result['persistent_constraints']=[]
    if known.get('capacity')=='none':
        result['persistent_constraints'].append('Do not add tasks or activities.')
    state['facts']=known
    state['pending_intent']=intent if result['route']=='clarify' else 'general'
    result['state']=state
    return result


def main():
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest='command',required=True)
    retrieval=sub.add_parser('search');retrieval.add_argument('query');retrieval.add_argument('--limit',type=int,default=6)
    planner=sub.add_parser('prepare');planner.add_argument('--request',required=True);planner.add_argument('--session')
    args=parser.parse_args()
    if args.command=='search':
        result={'version':VERSION,'evidence':search(args.query,args.limit)}
    else:
        request=json.loads(pathlib.Path(args.request).read_text(encoding='utf8'))
        session=pathlib.Path(args.session) if args.session else None
        state=json.loads(session.read_text(encoding='utf8')) if session and session.exists() else {}
        result=prepare(request['question'],request.get('facts'),state,request.get('intent'),request.get('query'))
        if session:
            session.parent.mkdir(parents=True,exist_ok=True)
            session.write_text(json.dumps(result['state'],ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    try:
        main()
    except (OSError,ValueError,KeyError) as error:
        print(json.dumps({'status':'runtime_error','reason':str(error)},ensure_ascii=False));sys.exit(1)
