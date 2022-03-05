import numpy as np
import matplotlib.pyplot as plt
from pylab import show, arange, sin, plot, pi, savefig

'''x = np.arange(0, 20, 0.1)
y = 30*np.sin(x)
plt.plot(x, y)
'''
t = arange(0.0, 2.0, 0.01)
s = sin(2 * pi * t)
plot(t, s)

x = [1, 2, 3]
y = [1, 2, 3]
plot(x, y)

savefig('fig_sinus.jpeg')
show()
