class Computwin < Formula
  desc "Model physical hardware and query connections for coding agents"
  homepage "https://computwin.org/"
  url "https://github.com/CompuTwin/computwin/releases/download/v0.2.0-preview.4/computwin-0.2.0-preview.4-aarch64-apple-darwin.tar.gz"
  version "0.2.0-preview.4"
  sha256 "feaafab91e9e2be779ec75b1bb4ba3e37237de3d550edc5a72ab2a49a18eba93"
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
    system bin/"computwin", "import", "local"
    assert_path_exists testpath/"my-computer/design/host.json"
    assert_path_exists testpath/"my-computer/host.graph/model.sqlite"
    brief = shell_output("#{bin}/computwin target brief my-computer/host.graph")
    assert_match "host", brief
    assert_match "L1 data", brief
    assert_match "byte lines", brief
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
