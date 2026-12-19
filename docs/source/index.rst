pyGanizer
=========

Unofficial Python client for the Google Issue Tracking system (Buganizer).


Quick Start
-----------

.. code-block:: bash

   pyganizer search "status:open" --per-page 25 -t chromium -t webrtc -t fuchsia


.. code-block:: python

   from pyganizer import Pyganizer

   client = Pyganizer(trackers=["chromium", "webrtc", "fuchsia"])

   results = client.search(query="status:open priority:p1", per_page=25)
   for issue in results.issues:
     print(f"#{issue.id} [{issue.status.name}] {issue.title}")

   client.close()


.. toctree::
   :hidden:

   installation
   usage
   api_reference
   api_audit
   changelog
