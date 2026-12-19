"""Regresi siklus hidup toolbar Tk dengan Figure/clear/draw Matplotlib nyata."""
from contextlib import ExitStack, redirect_stdout, redirect_stderr
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.image import imsave

from kurva_visual import _buka_jendela_grafik


class Widget:
    def __init__(self,*args,**kwargs):
        self.destroyed=False
        self.cancelled=[]
    def pack(self,**kwargs):
        pass
    def destroy(self):
        self.destroyed=True
    def after_cancel(self,id):
        self.cancelled.append(id)


class Toolbar(Widget):
    instances=[]
    def __init__(self,canvas,*args,**kwargs):
        super().__init__()
        self.canvas=canvas
        canvas.toolbar=self
        self.instances.append(self)
    def update(self):
        if self.destroyed:
            raise RuntimeError('invalid command name ".!notebook.!frame.!navigationtoolbar2tk.!button2"')
    def _wait_cursor_for_draw_cm(self):
        from contextlib import nullcontext
        return nullcontext()


class Canvas(FigureCanvasAgg):
    instances=[]
    def __init__(self,figure,master=None):
        super().__init__(figure)
        self.widget=Widget()
        self._idle_draw_id=None
        self._event_loop_id=None
        self.instances.append(self)
    def get_tk_widget(self):
        return self.widget


class Notebook(Widget):
    def __init__(self,root):
        super().__init__()
        root.tabs=self
        self.frames=[]
        self.current=0
        self.callback=None
    def add(self,frame,**kwargs):
        self.frames.append(frame)
    def select(self):
        return self.current
    def index(self,selection):
        return selection
    def bind(self,event,callback):
        self.callback=callback
    def switch(self,index):
        from types import SimpleNamespace
        self.current=index
        self.callback(SimpleNamespace(widget=self))


class Root(Widget):
    def __init__(self,action):
        super().__init__()
        self.action=action
        self.pending=[]
    def title(self,*args):
        pass
    def geometry(self,*args):
        pass
    def protocol(self,*args):
        pass
    def quit(self):
        pass
    def after_idle(self,callback):
        self.pending.append(callback)
        return str(len(self.pending))
    def flush(self):
        while self.pending:
            self.pending.pop(0)()
    def mainloop(self):
        self.flush()
        self.action(self)
        self.flush()


class TkGrafikTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.files=[Path(self.tmp.name)/f'{i}.png' for i in range(2)]
        for i,p in enumerate(self.files):
            imsave(p,np.full((8,8,3),0.2+i*0.5))
        Canvas.instances=[]
        Toolbar.instances=[]

    def viewer(self,action,files=None):
        # Hanya widget Tk yang disimulasikan; Figure.clear()/draw() tetap asli.
        import tkinter
        from tkinter import ttk
        from matplotlib.backends import backend_tkagg
        root=Root(action)
        with ExitStack() as stack:
            stack.enter_context(patch.object(tkinter,'Tk',return_value=root))
            stack.enter_context(patch.object(ttk,'Notebook',Notebook))
            stack.enter_context(patch.object(ttk,'Frame',Widget))
            stack.enter_context(patch.object(ttk,'Label',Widget))
            stack.enter_context(patch.object(backend_tkagg,'FigureCanvasTkAgg',Canvas))
            stack.enter_context(patch.object(backend_tkagg,'NavigationToolbar2Tk',Toolbar))
            stack.enter_context(redirect_stdout(io.StringIO()))
            stack.enter_context(redirect_stderr(io.StringIO()))
            _buka_jendela_grafik(files or self.files,'Kasus pengguna')
        self.assertTrue(root.destroyed)

    def test_pindah_tab_berulang_tidak_mengakses_toolbar_yang_dihapus(self):
        def action(root):
            for index in [1,0,1,0]:
                root.tabs.switch(index)
                root.flush()
                self.assertTrue(Canvas.instances[-1].figure.axes)
                self.assertFalse(Canvas.instances[-1].widget.destroyed)
        self.viewer(action)
        self.assertGreaterEqual(len(Canvas.instances),5)
        self.assertTrue(all(c.widget.destroyed for c in Canvas.instances))
        self.assertTrue(all(t.destroyed for t in Toolbar.instances))

    def test_png_rusak_tidak_menghalangi_kembali_ke_tab_valid(self):
        self.files[1].write_bytes(b'bukan gambar PNG')
        def action(root):
            root.tabs.switch(1)
            root.flush()
            root.tabs.switch(0)
            root.flush()
            self.assertTrue(Canvas.instances[-1].figure.axes)
        self.viewer(action)

    def test_menutup_jendela_melepas_canvas_dan_toolbar(self):
        self.viewer(lambda root: None)
        self.assertEqual(len(Canvas.instances),1)
        self.assertTrue(Canvas.instances[0].widget.destroyed)
        self.assertTrue(Toolbar.instances[0].destroyed)

    def test_callback_canvas_lama_dibatalkan_sebelum_widget_dihapus(self):
        def action(root):
            old=Canvas.instances[-1]
            old._idle_draw_id='draw-lama'
            old._event_loop_id='loop-lama'
            root.tabs.switch(1)
            root.flush()
            self.assertEqual(old.widget.cancelled,['draw-lama','loop-lama'])
            self.assertIsNone(old.toolbar)
            self.assertIsNone(old._idle_draw_id)
        self.viewer(action)


if __name__=='__main__':
    unittest.main()
