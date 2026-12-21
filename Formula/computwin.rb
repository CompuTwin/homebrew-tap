class Computwin < Formula
  desc "Model physical hardware and query connections for coding agents"
  homepage "https://computwin.org/"
  url "https://github.com/CompuTwin/computwin/releases/download/v0.2.0-preview.2/computwin-0.2.0-preview.2-aarch64-apple-darwin.tar.gz"
  version "0.2.0-preview.2"
  sha256 "38251b2d672a9573706bdc8119c328237c09f053497322c598969cb153e73ac4"
  license any_of: ["MIT", "Apache-2.0"]

  depends_on arch: :arm64
  depends_on macos: :sonoma

  def install
    bin.install "bin/computwin"
    share.install "share/computwin"
    doc.install "licenses"
  end

  test do
    assert_equal "computwin #{version}", shell_output("#{bin}/computwin --version").strip
    board = pkgshare/"examples/designs/xiao-uart-cluster/design.v"
    system bin/"computwin", "build", board, "--require-checked", "-o", "board.graph"
    trace = shell_output("#{bin}/computwin trace board.graph --from carrier/host/tx1 --to 'carrier/sockets[1]/node/D7'")
    assert_match "rx_trace", trace
    assert_match "Hardware groups: 6", shell_output("#{bin}/computwin target brief board.graph")
    system bin/"computwin", "init", "fabric"
    system bin/"computwin", "validate", "fabric/design.v"
    system bin/"computwin", "build", "fabric/design.v", "--require-checked", "-o", "fabric.graph"
    failure = JSON.parse(shell_output("#{bin}/computwin simulate fabric.graph --json --fail-scope 'hosts[0]/server'"))
    assert_equal "computwin.simulation.v1", failure.fetch("format")
    assert_equal "hosts[0]/server", failure.dig("scenarios", 0, "failed_parts", 0, "path")
    assert_path_exists pkgshare/"examples/quickstart/run.py"
    assert_path_exists pkgshare/"examples/designs/gb200-16rack/design.v"
  end
end
