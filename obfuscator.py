import base64
import gzip
import re
import textwrap
from typing import Tuple

import discord
from discord import app_commands
from discord.ext import commands


def extract_code(raw: str) -> str:
    fence = re.search(r"```(?:\w+)?\n([\s\S]*?)```", raw)
    if fence:
        return fence.group(1).strip()
    return raw.strip()


def obfuscate_python(source: str) -> str:
    payload_bytes = gzip.compress(source.encode("utf-8"))
    payload_b64 = base64.b64encode(payload_bytes).decode("ascii")
    return textwrap.dedent(
        f"""\
        # Obfuscated with PhaseBase Python Obfuscator
        import base64
        import gzip

        _payload = "{payload_b64}"
        _code = gzip.decompress(base64.b64decode(_payload)).decode("utf-8")
        exec(_code)
        """
    ).strip()


def obfuscate_js(source: str) -> str:
    payload = base64.b64encode(gzip.compress(source.encode("utf-8"))).decode("ascii")
    return textwrap.dedent(
        f"""\
        // Obfuscated with PhaseBase JavaScript Obfuscator
        (() => {{
          const _payload = "{payload}";
          const _binary = atob(_payload);
          const _bytes = Uint8Array.from(_binary, c => c.charCodeAt(0));
          const _stream = new Blob([_bytes]).stream().pipeThrough(new DecompressionStream("gzip"));

          new Response(_stream).arrayBuffer().then(buf => {{
            const _code = new TextDecoder().decode(buf);
            (0, eval)(_code);
          }});
        }})();
        """
    ).strip()


def obfuscate_lua(source: str) -> str:
    enc = base64.b64encode(source.encode("utf-8")).decode("ascii")
    return textwrap.dedent(
        f"""\
        -- PhaseBase Lua Obfuscation
        local _="{enc}"
        local b='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
        function d(data)
          data = string.gsub(data, '[^'..b..'=]', '')
          return (data:gsub('.', function(x)
            if (x == '=') then return '' end
            local r,f='',(b:find(x)-1)
            for i=6,1,-1 do
              r=r..(f%2^i-f%2^(i-1)>0 and '1' or '0')
            end
            return r;
          end):gsub('%d%d%d?%d?%d?%d?%d?%d?', function(x)
            if (#x ~= 8) then return '' end
            local c=0
            for i=1,8 do
              c=c+(x:sub(i,i)=='1' and 2^(8-i) or 0)
            end
            return string.char(c)
          end))
        end

        load(d(_))()
        """
    ).strip()


def obfuscate_html(source: str) -> str:
    enc = base64.b64encode(source.encode("utf-8")).decode("ascii")
    return textwrap.dedent(
        f"""\
        <!DOCTYPE html>
        <html>
        <body>
        <script>
        const data = "{enc}";
        document.write(decodeURIComponent(escape(atob(data))));
        </script>
        </body>
        </html>
        """
    ).strip()


def obfuscate_java(source: str) -> str:
    payload = base64.b64encode(gzip.compress(source.encode("utf-8"))).decode("ascii")
    return textwrap.dedent(
        f"""\
        // Obfuscated with PhaseBase Java Obfuscator
        import java.io.*;
        import java.net.*;
        import java.nio.charset.StandardCharsets;
        import java.util.*;
        import java.util.zip.*;
        import javax.tools.*;

        public class PhaseBaseJava {{
          private static final String PAYLOAD = "{payload}";

          public static void main(String[] args) throws Exception {{
            byte[] packed = Base64.getDecoder().decode(PAYLOAD);
            try (GZIPInputStream g = new GZIPInputStream(new ByteArrayInputStream(packed))) {{
              String source = new String(g.readAllBytes(), StandardCharsets.UTF_8);
              compileAndRun(source);
            }}
          }}

          private static void compileAndRun(String source) throws Exception {{
            JavaCompiler compiler = ToolProvider.getSystemJavaCompiler();
            if (compiler == null) {{
              throw new IllegalStateException("No Java compiler found. Run with a JDK, not a JRE.");
            }}

            String className = "Payload";
            JavaFileObject file = new SimpleJavaFileObject(
                URI.create("string:///" + className + ".java"),
                JavaFileObject.Kind.SOURCE) {{
              @Override public CharSequence getCharContent(boolean ignoreEncodingErrors) {{
                return source;
              }}
            }};

            boolean ok = compiler.getTask(null, null, null, null, null, List.of(file)).call();
            if (!ok) throw new RuntimeException("Compilation failed.");

            URLClassLoader loader = URLClassLoader.newInstance(new URL[] {{ new File(".").toURI().toURL() }});
            Class<?> cls = loader.loadClass(className);
            cls.getMethod("main", String[].class).invoke(null, (Object) new String[0]);
          }}
        }}
        """
    ).strip()


def obfuscate_c(source: str) -> str:
    payload = base64.b64encode(source.encode("utf-8")).decode("ascii")
    return textwrap.dedent(
        f"""\
        // Obfuscated with PhaseBase C Obfuscator
        #include <stdio.h>
        #include <stdlib.h>
        #include <string.h>

        static const char *PAYLOAD = "{payload}";
        static const char B64[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

        unsigned char* b64decode(const char* in, size_t* out_len){{
            size_t len = strlen(in);
            unsigned char *out = (unsigned char*)malloc(len*3/4+3);
            size_t j=0; int val=0, valb=-8;
            for(size_t i=0;i<len;i++){{
                char c=in[i];
                if(c=='=') break;
                const char *p=strchr(B64,c);
                if(!p) continue;
                val=(val<<6)+(int)(p-B64);
                valb+=6;
                if(valb>=0){{ out[j++]=(unsigned char)((val>>valb)&0xFF); valb-=8; }}
            }}
            *out_len=j;
            return out;
        }}

        int main(){{
            size_t len=0;
            unsigned char* data = b64decode(PAYLOAD,&len);
            FILE* f = fopen("payload.c","wb");
            fwrite(data,1,len,f);
            fclose(f);
            free(data);
            system("gcc payload.c -o payload && ./payload");
            return 0;
        }}
        """
    ).strip()


def obfuscate(lang: str, source: str) -> tuple[str, str]:
    match lang:
        case "python":
            return "python", obfuscate_python(source)
        case "javascript":
            return "javascript", obfuscate_js(source)
        case "lua":
            return "lua", obfuscate_lua(source)
        case "html":
            return "html", obfuscate_html(source)
        case "java":
            return "java", obfuscate_java(source)
        case "c":
            return "c", obfuscate_c(source)
    raise ValueError("Unsupported language")


class Obfuscator(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="obf", description="Obfuscate code and return a runnable stub.")
    @app_commands.describe(
        lang="Language to obfuscate",
        code="Code to obfuscate (paste raw or fenced)",
    )
    @app_commands.choices(
        lang=[
            app_commands.Choice(name="python", value="python"),
            app_commands.Choice(name="javascript", value="javascript"),
            app_commands.Choice(name="lua", value="lua"),
            app_commands.Choice(name="html", value="html"),
            app_commands.Choice(name="java", value="java"),
            app_commands.Choice(name="c", value="c"),
        ]
    )
    async def obf(self, interaction: discord.Interaction, lang: app_commands.Choice[str], code: str):
        src = extract_code(code)
        if not src:
            await interaction.response.send_message("⚠️ Provide some code to obfuscate.", ephemeral=True)
            return
        if len(src) > 12000:
            await interaction.response.send_message("⚠️ Code too long (max ~12k chars).", ephemeral=True)
            return
        try:
            fence, stub = obfuscate(lang.value, src)
        except Exception as e:
            await interaction.response.send_message(f"❌ Error: {e}", ephemeral=True)
            return
        await interaction.response.send_message(f"```{fence}\n{stub}\n```", ephemeral=False)


async def setup(bot: commands.Bot):
    await bot.add_cog(Obfuscator(bot))
