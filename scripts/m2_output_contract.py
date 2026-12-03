"""Per-page identities shared by static and hydrated M2 smoke checks."""
from collections import Counter

PAGES = {
    'm2-results': {
        'heading': 'Kết quả M2',
        'tables': ('M2-C1','M2-C1-status','M2-C2','M2-C3','M2-C4','M2-C4-depth','M2-C5','M2-C6','M2-C6-distribution','M2-C7','M2-C7-types','M2-C8'),
        'figures': tuple(f'M2-C{i}-F' for i in range(1,8)),
    },
    'm2-performance': {
        'heading': 'Hiệu năng và evidence M2',
        'tables': ('M2-C9','M2-C9-cohort','M2-C10','M2-C10-gaps'),
        'figures': ('M2-C9-time','M2-C9-rss'),
    },
}
HEADINGS = {**{route:page['heading'] for route,page in PAGES.items()},
    'overview-1':'Milestone 2 — Phân tích và chuẩn hóa',
    'm2-methodology':'Phương pháp parsing và hierarchy',
    'm2-standardization':'Standardization và deduplication',
    'm2-limitations':'Giới hạn và rubric mapping M2',
    'm2-reproducibility':'Freeze, provenance và tái tạo M2'}


def figure_ids(images):
    return [item['alt'].split(' — ',1)[0] for item in images if item.get('alt','').startswith('M2-C')]


def matches_figures(route,images):
    actual=[item for item in images if item.get('alt','').startswith('M2-C')]
    return Counter(figure_ids(actual))==Counter(PAGES[route]['figures']) and all(item.get('ok') for item in actual)


def verify_page(route,tables,images):
    if Counter(tables)!=Counter(PAGES[route]['tables']):raise ValueError('Missing/duplicate M2 table output: '+route)
    if not matches_figures(route,images):raise ValueError('Missing/duplicate/unloaded M2 figure output: '+route)
