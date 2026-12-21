from henterm import *

console = Terminal("Example")
console.log("Test")
console.error("test Error")

loadingbar  = progressBar("Going through loop - 1")
loadingbar2 = progressBar("Going through loop - 2")
loadingbar3 = progressBar("Going through loop - 3")
loadingbar4 = progressBar("Going through loop - 4")
loadingbar5 = progressBar("Going through loop - 5")
loadingbar6 = progressBar("Going through loop - 6")
Total_Iterations = progressBar("Total Iterations")


time.sleep(2.5)

console.append_bar(loadingbar)
console.append_bar(loadingbar2)
console.append_bar(loadingbar3)
console.append_bar(loadingbar4)
console.append_bar(loadingbar5)
console.append_bar(loadingbar6)
console.append_bar(Total_Iterations)

console.log("Loading bars")

for i in range(10000):
    if i in [10, 100, 250, 500, 750, 1000, 2500, 5000, 7500, 10000]:
        console.log(f"loops iteration {i}/10000")
    Total_Iterations.update(float(i/10000) * 100)
    percentage = ((i + 1) / 1000) * 100
    loadingbar.update(float(percentage))
    loadingbar2.update(float(percentage * 10))
    loadingbar3.update(float(percentage * 3))
    loadingbar4.update(float(percentage * 12))
    loadingbar5.update(float(percentage * 0.5))
    loadingbar6.update(float(percentage * 6))
    time.sleep(0.01)