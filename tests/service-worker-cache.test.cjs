const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

async function main() {
  const origin = "https://example.test";
  const handlers = {};
  const stored = new Map([[origin + "/static/style.css", "unversioned old style"]]);
  const network = [];
  const key = request => typeof request === "string" ? request : request.url;
  const cache = {
    match: async request => stored.get(key(request)),
    put: async (request, response) => { stored.set(key(request), response); }
  };
  const sandbox = {
    URL,
    self: {
      location: {origin},
      addEventListener: (name, handler) => { handlers[name] = handler; }
    },
    caches: {
      open: async name => {
        assert.equal(name, "kokeniwa-__BUILD_VERSION__");
        return cache;
      },
      match: async () => { throw new Error("Global cache lookup can return stale assets"); }
    },
    fetch: async request => {
      network.push(request.url);
      const response = {ok: true, version: request.url, clone() { return this; }};
      return response;
    }
  };
  vm.runInNewContext(fs.readFileSync("site/static/sw.js", "utf8"), sandbox);
  async function requestVersion(version) {
    const request = {method: "GET", url: origin + "/static/style.css?v=" + version};
    let result;
    handlers.fetch({request, respondWith: promise => { result = promise; }});
    assert.ok(result);
    return result;
  }
  const first = await requestVersion("new");
  assert.equal(first.version, origin + "/static/style.css?v=new");
  assert.equal(await requestVersion("new"), first);
  const second = await requestVersion("newer");
  assert.equal(second.version, origin + "/static/style.css?v=newer");
  assert.deepEqual(network, [origin + "/static/style.css?v=new", origin + "/static/style.css?v=newer"]);
  console.log("Versioned static assets use their exact cache keys");
}
main().catch(error => { console.error(error); process.exitCode = 1; });
