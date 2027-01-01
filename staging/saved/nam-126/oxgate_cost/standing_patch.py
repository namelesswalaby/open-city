import sys
p=sys.argv[1]; t=open(p,encoding='utf-8').read()
def r(a,b):
    global t
    assert t.count(a)==1,(a,t.count(a)); t=t.replace(a,b)
r('const VIEW_SECS := 3.0','const VIEW_SECS := 15.0')
r('			cam.look_at_from_position(main.ground(from)','			p.global_position = main.ground(from + (from - at).normalized() * 2.0) + Vector3.UP * 0.3\n			cam.look_at_from_position(main.ground(from)')
r('- began < 3000 or (main.city._to_build.size() > 0 and Time.get_ticks_msec() - began < 30000)','- began < 20000 or (main.city._to_build.size() > 0 and Time.get_ticks_msec() - began < 90000)')
r('middle frame %.2f ms, GPU','middle frame %.2f ms, 99th %.2f, worst %.2f, GPU')
r('n / t, ms[n / 2],','n / t, ms[n / 2], ms[int(n * 0.99)], ms[-1],')
open(p,'w',encoding='utf-8',newline='\n').write(t)
