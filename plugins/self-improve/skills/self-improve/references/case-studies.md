# Five passes of the loop

All on one project, from which this skill was extracted: a Bun program booted in a
one-vCPU Linux microVM. The metric was milliseconds from launching the hypervisor to the
program's first output line. The lessons are general; the numbers are that project's.
Pass 4 was a search in all but name: choosing which of many kernel initcalls to skip is a
`greedy-subset` space, and its corpus gap and mutation show how to verify one.

## 1. Rejected: fast Zstandard initramfs

- **Idea:** a 32% smaller boot image should load faster.
- **Evidence:** decoded bytes equal the pinned archive; one-byte mutation rejected.
- **Gate:** 12 of 16 pairs and 5%, set before timing.
- **Result:** 7 of 16 wins, median −0.58%. Rejected. Decompression cost what loading saved.
- **Lesson:** a plausible idea with perfect equivalence evidence still lost. Without the
  gate it would have shipped. Re-run after later promotions, it lost 0 of 18.

## 2. Accepted: quiet kernel console

- **How it was found:** reading the boot log showed about 19 kB of kernel messages pushed
  through an emulated serial port before the program started.
- **Observable:** program console lines, with kernel log records filtered out.
- **Result:** 16 of 16 wins, 41% median paired improvement.
- **Weaknesses, which shaped the next version of the loop:** the target was found by
  guessing, not profiling; the gate was set after peeking; the default was edited before
  the gate ran; one workload, one boot per configuration was compared; the theorem was
  close to a restatement of equality.

## 3. Accepted: root filesystem on persistent memory

- **Attribution:** two thirds of the time was kernel start to PID 1, including unpacking a
  110 MiB archive that the hypervisor had first copied into guest memory.
- **Candidate:** the same file tree as an ext4 image, mapped into the guest and paged in on
  demand.
- **Observable:** console lines of six workloads, including one that lists every file with
  mode, owner and SHA-256, plus the image file's digest staying unchanged.
- **Mutation:** a changed log byte, and a real boot of an image with one changed byte.
- **Gate (in the manifest):** 14 of 18, 20%, at most 5% regression in exit time or memory.
- **Result:** 18 of 18 wins, 30% against a 9% noise floor; memory −62%. Promoted by the
  runner. All 54 benchmark boots were also checked for equal output.
- **Lessons:**
  - The host ran about 2.7× faster than in pass 2 for unknown reasons. Only the paired,
    interleaved comparison stayed meaningful.
  - CPU pinning looked like a 2× win in a sequential test and was pure drift.
  - A variant that could not mount its root rebooted forever. Every run needs a timeout.
  - The equivalence had real edges worth stating: a fixed-size root where the old one
    could grow, and file timestamps outside the comparison.

## 4. Accepted: skip unused kernel initcalls

- **Attribution, one level deeper:** the phase profile only said "kernel entry to PID 1".
  A probe booted with `initcall_debug` ranked every initcall; nine were for devices and
  features the guest never uses.
- **Corpus gap closed first:** skipping RNG and clocksource drivers could change
  randomness and time, which no workload covered. Adding one changed the image, so the
  baseline was re-pinned as a stated step.
- **Second observable:** the console checker ignores kernel records, so the adapter also
  rejected any kernel warning the reference never printed.
- **Mutation by the same knob:** a real boot that also skipped an initcall the guest needs
  (`chr_dev_init`, the console) was rejected.
- **Gate:** set from the probe estimate before any end-to-end timing: 14 of 18, 10%.
- **Result:** 18 of 18, 21% against a 6% noise floor; memory −14%. Promoted.
- **Lesson:** a 10–20 ms stall moved between core initcalls from boot to boot. Single
  probe boots misranked candidates; take medians over several before choosing.

## 5. Accepted cost: Mjolnir's boot agent

- **Not a gain:** the guest needed an agent so the host could reseed its random generator
  and set its clock after a snapshot restore. The loop was used to price the change: the
  gate allowed at most 10% later output and exit, and at most 5% more memory.
- **Reference choice:** the committed image with no device, not the new image with the
  agent switched off, so the price includes the image change, the new init and the device.
- **Intended differences named exactly:** the file listing could differ only by the new
  init, the agent and a new workload, each matching the bytes the build produced.
- **Functional check of the addition:** a real boot answered the host's restore requests
  while the program ran. The mutation was a real boot whose kernel lacked the vsock
  transport. Its error was first misleading ("file not found" after the VM had exited),
  so the client now reports every error seen while it waited.
- **Result:** 9.7% slower in the recorded run and 4.9% in a recheck, against noise
  floors of 15.5% and 14%. Both passed; promoted.
- **Lesson:** when the noise floor exceeds the measured cost, a pass by 0.3 points is not a
  precise figure. Re-run it and report the range.
