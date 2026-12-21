from henterm import *

console = Terminal()
console.log("Test")
console.error("test Error")

loadingbar  = progressBar("Going through loop")
loadingbar2 = progressBar("Going through loop")
loadingbar3 = progressBar("Going through loop")
loadingbar4 = progressBar("Going through loop")
loadingbar5 = progressBar("Going through loop")
loadingbar6 = progressBar("Going through loop")


time.sleep(2.5)

console.append_bar(loadingbar)
console.append_bar(loadingbar2)
console.append_bar(loadingbar3)
console.append_bar(loadingbar4)
console.append_bar(loadingbar5)
console.append_bar(loadingbar6)

console.log("Loading bars")

for i in range(10000):
    percentage = ((i + 1) / 1000) * 100
    loadingbar.update(float(percentage))
    loadingbar2.update(float(percentage * 10))
    loadingbar3.update(float(percentage * 3))
    loadingbar4.update(float(percentage * 12))
    loadingbar5.update(float(percentage * 0.5))
    loadingbar6.update(float(percentage * 6))
    time.sleep(0.01)