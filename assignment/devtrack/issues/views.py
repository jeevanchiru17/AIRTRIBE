from issues.models import Reporter, Issue, CriticalIssue, LowPriorityIssue
import json
import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt  # to avoid 403 forbidden
from django.conf import settings

REPORTERS = os.path.join(settings.BASE_DIR, 'reporters.json')
ISSUES_FILES = os.path.join(settings.BASE_DIR, 'issues.json')


def read_json(path):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return []
    with open(path) as f:
        return json.load(f)


def write_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)


@csrf_exempt
def reporters(request):
    if request.method == 'POST':
        body = json.loads(request.body)
        reporter = Reporter(body['id'], body['name'], body['email'], body['team'])
        try:
            reporter.validate()
        except ValueError as e:
            return JsonResponse({'error': str(e)}, status=400)
        data = read_json(REPORTERS)
        data.append(reporter.to_dict())
        write_json(REPORTERS, data)
        return JsonResponse(reporter.to_dict(), status=201)

    data = read_json(REPORTERS)
    reporters_id = request.GET.get('id')
    if reporters_id:
        for r in data:
            if r['id'] == int(reporters_id):
                return JsonResponse(r)
        return JsonResponse({'error': 'Reporter not found'}, status=404)
    return JsonResponse(data, safe=False)


@csrf_exempt
def issues(request):
    if request.method == 'POST':
        body = json.loads(request.body)
        args = (body['id'], body['title'], body['description'],
                body['status'], body['priority'], body['reporter_id'])

        if body['priority'] == 'critical':
            issue = CriticalIssue(*args)
        elif body['priority'] == 'low':
            issue = LowPriorityIssue(*args)
        else:
            issue = Issue(*args)

        try:
            issue.validate()
        except ValueError as e:
            return JsonResponse({'error': str(e)}, status=400)

        if not any(r['id'] == issue.reporter_id for r in read_json(REPORTERS)):
            return JsonResponse({'error': 'Reporter not found'}, status=404)

        data = read_json(ISSUES_FILES)
        data.append(issue.to_dict())
        write_json(ISSUES_FILES, data)

        response_data = issue.to_dict()
        response_data['message'] = issue.describe()
        return JsonResponse(response_data, status=201)

    data = read_json(ISSUES_FILES)
    issue_id = request.GET.get('id')
    status = request.GET.get('status')

    if issue_id:
        for issue in data:
            if issue['id'] == int(issue_id):
                return JsonResponse(issue)
        return JsonResponse({'error': 'Issue not found'}, status=404)

    if status:
        filtered = [i for i in data if i['status'] == status]
        return JsonResponse(filtered, safe=False)

    return JsonResponse(data, safe=False)