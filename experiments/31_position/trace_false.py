import position_test
import receiver
import softcode
from binascii import crc_hqx

position_test.base = 90000

original_decode = receiver.decode
original_list = receiver.list_decode
original_check = softcode.check

method = ""
position = None
attempt = 0

def trace_check(output):
    result = original_check(output)

    if result and position == 4.632:
        raw = ''.join(map(str,output[::-1][:-6]))
        received_crc = int(raw[140:],2)
        calculated_crc = crc_hqx(
            result.ljust(28).encode(),65535
        )

        print("\nACCEPTED CANDIDATE")
        print("Method:",method)
        print("Attempt:",attempt)
        print("Message:",repr(result))
        print("Received CRC:",received_crc)
        print("Calculated CRC:",calculated_crc)
        print("CRC passed:",received_crc==calculated_crc)

    return result

def trace_decode(x):
    global method,attempt
    method = "Standard Viterbi"
    attempt += 1
    return original_decode(x)

def trace_list(x,k=8):
    global method,attempt
    method = "List Viterbi"
    attempt += 1
    return original_list(x,k=k)

original_receive = position_test.receive

positions = iter([
    0,1,2,3,4,4.632,5,6,7,8,8.463,9,9.264
])

def trace_receive(rx):
    global position,attempt
    position = next(positions)
    attempt = 0
    return original_receive(rx)

softcode.check = trace_check
receiver.decode = trace_decode
receiver.list_decode = trace_list
position_test.receive = trace_receive

channel = list(position_test.names).index("18_15_53")
rows = position_test.trial(3,channel)

for r in rows:
    if r["position"] == 4.632:
        print("\nFINAL RESULT")
        print("Expected:",r["expected"])
        print("Recovered:",r["recovered"])
        print("False acceptance:",r["false"])
