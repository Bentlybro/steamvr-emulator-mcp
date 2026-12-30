#pragma once
#include "../shared_state.h"

// Opens the shared block, or makes it with a person standing still. Null if Windows refuses.
SharedState* OpenLink();
void CloseLink();
