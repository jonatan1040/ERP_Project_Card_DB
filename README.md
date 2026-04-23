exe version 1.4.1 fix:
* included uplink/downlink mulitple freqs + downlink/uplink evm tests

exe version 1.4.1 fix:
* voltage sweep test is now working for both 8x8x/16x16 systems

exe version 1.4.0 fix:
* oscillation test get working point from eirp (have issue with voltagesweep use 1.4.1 instead)

exe version 1.3.9 fix:
* change awake_off in firstprep

exe version 1.3.8 fix:
* added 8x8 dku no wifi ability

exe version 1.3.6 fix:
* fixed first prep crash on get_cpld and get_register_222 and get_PICReadWriteMsg functions"
* add motor gui + automation
+ downlink can run on multipule freqs
* added downlink evm test 

exe version 1.2.5 new features:
* at finish instead of popup message that test finished now its a window message that does not block the gui log screen

exe version 1.2.4 new features:
* gps test is now first.
* added up_down_converter_gui project

exe version 1. fix:
* if downlink and its evm for each frequency is not pass then the test finish
* when download evm running for each freq of downlink