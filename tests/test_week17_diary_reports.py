"""Invented populations and release boundaries only."""
import pytest
from tools import week17_diary_reports as reports


def test_all_suppressed_means_no_descriptive_estimates():
    data=[dict(key=['sample',k],status='suppress') for k in range(24)]
    reports.diary_scope(data)
    data[2]['status']='eligible'
    with pytest.raises(ValueError):
        reports.diary_scope(data)


def test_one_supported_cohort_cannot_replace_the_index():
    data=[dict(source='0076',carry=True,attenuation=True,joint=True,components=True),
          dict(source='0057',carry=False,attenuation=None,joint=False,components=False),
          dict(source='0075',carry=False,attenuation=None,joint=False,components=False)]
    eligible=dict(carry='distinct',attenuation='identical')
    reports.play_scope(data,eligible,'small split')
    for status in ['distinct','small difference']:
        with pytest.raises(ValueError):
            reports.play_scope(data,dict(eligible,attenuation=status),'small split')
    with pytest.raises(ValueError):
        reports.play_scope(data,eligible,'unresolved')
    data[1]['carry']=True
    with pytest.raises(ValueError):
        reports.play_scope(data,eligible,'small split')
