from henterm import *

console = Terminal("Example")
console.log("Test Log")
console.error("Test Error")
console.success("Test Success")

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

for i in range(101):
    if i in [10, 100, 250, 500, 750, 1000, 2500, 5000, 7500, 10000]:
        console.log(f"loops iteration {i}/10000")
    Total_Iterations.update(float(i/100) * 100)
    percentage = ((i + 1) / 10) * 100
    loadingbar.update(float(percentage))
    loadingbar2.update(float(percentage * 10))
    loadingbar3.update(float(percentage * 3))
    loadingbar4.update(float(percentage * 12))
    loadingbar5.update(float(percentage * 0.5))
    loadingbar6.update(float(percentage * 6))
    time.sleep(0.01)

time.sleep(2)
# Clear Original Box
console.console_box.clear_text()

# make boxes
custom_box = Box(Text("Example Box", alignment="center"))

# add the main box
console.main_box.add_box(custom_box)

time.sleep(1)

# enable a header with the name
custom_box.add_header(None)

time.sleep(1)

# add Text

custom_box.add_text(Text("Hello"))

time.sleep(.5)

# Clear The console

custom_box.clear_text()

time.sleep(.5)

# add Aligned text

custom_box.add_text(Text("Aligned left", alignment="left"))
custom_box.add_text(Text("Aligned Center", alignment="center"))
custom_box.add_text(Text("Aligned Right", alignment="right"))

time.sleep(1.5)



# add Coloured text

custom_box.add_text(Text(f"{RED}Coloured{RESET} {GREEN}Text{RESET}"))

time.sleep(1)


# add a footer

custom_box.add_footer(Text("Cool Footer", alignment="left"))
time.sleep(.5)
custom_box.add_footer(Text("Cool Footer", alignment="center"))
time.sleep(.5)
custom_box.add_footer(Text("Cool Footer", alignment="right"))
time.sleep(1)

#disable Footer
custom_box.footer = False

time.sleep(1)

#disable header
custom_box.header = False

time.sleep(1)

# add a progress Bar
example_progress = progressBar("Example Progress", annouce_success=False)
custom_box.progress_bars.append(example_progress)

for i in range(101):
    example_progress.update(i)
    time.sleep(0.1)

#enable Footer
custom_box.footer = True

time.sleep(1)

#enable header
custom_box.header = True

time.sleep(1)

# add a progress Bar
example_progress = progressBar("Example Progress", annouce_success=False)
custom_box.progress_bars.append(example_progress)

for i in range(101):
    example_progress.update(i)
    time.sleep(0.1)


#Bring back to other display
console.terminate()