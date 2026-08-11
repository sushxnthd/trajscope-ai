from trajscope.core import Event, attribute, critical_path

def test_failed_tool_ranks_first():
    xs=[Event('a','reasoning',True,10,.9),Event('b','tool',False,2000,.2,'a'),Event('c','action',True,20,.9,'b')]
    assert attribute(xs)[0].event_id=='b'
    assert critical_path(xs)==['a','b']


def test_normalize_sums_to_one():
    from trajscope.core import normalize
    xs=[Event('a','tool',False),Event('b','action',True,parent='a')]
    assert abs(sum(x.score for x in normalize(attribute(xs)))-1)<1e-9

def test_compare_detects_regression():
    from trajscope.core import compare
    before=[Event('x','tool',True,20,.9)]; after=[Event('x','tool',False,2000,.2)]
    assert compare(before,after)['x']>0
